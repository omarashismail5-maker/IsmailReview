
import json

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from main import classify_input
from review_engine import build_review_input
from llm_client import generate_ai_review

from io import BytesIO
from pathlib import Path
from resume_parser import extract_resume_text

from fastapi.responses import Response
from pdf_exporter import generate_review_pdf

from security import (
    validate_text,
    MAX_DRAFT_LENGTH,
    MAX_JOB_DESCRIPTION_LENGTH,
    MAX_RESUME_TEXT_LENGTH
)


# Create our FastAPI application.
app = FastAPI(title="IsmailReview API")


# Allow our React frontend to communicate with FastAPI.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


# Verify that the backend is running.
@app.get("/health")
def health_check():
    return {"status": "ok", "app": "IsmailReview"}


# Define the expected writing-review request.
class WritingReviewRequest(BaseModel):
    draft: str

# Define the expected PDF export request.
class PDFExportRequest(BaseModel):
    review: dict

# Review a writing submission using our existing LLM.
@app.post("/review/writing")
def review_writing(request: WritingReviewRequest):

    # Validate the writing submission.
    try:
        draft = validate_text(
            request.draft,
            MAX_DRAFT_LENGTH,
            "Draft"
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    # Identify the writing type.
    input_type = classify_input(draft)

    # Serialize the writing submission.
    review_input = build_review_input(draft=draft)

    # Generate feedback using trusted writing instructions.
    ai_review = generate_ai_review(
        review_input,
        task="writing",
        input_type=input_type
    )

    try:
        # Convert the LLM response into JSON.
        review = json.loads(ai_review)

    except (json.JSONDecodeError, TypeError) as error:
        raise HTTPException(
            status_code=502,
            detail="AI review failed. Please check the API configuration."
        ) from error

    return {
        "input_type": input_type,
        "review": review
    }

async def process_resume_upload(file: UploadFile) -> str:
    """Validate an uploaded resume and extract its text."""

    try:
        # Validate the file extension.
        extension = Path(file.filename or "").suffix.lower()

        if extension not in [".pdf", ".docx"]:
            raise HTTPException(
                status_code=400,
                detail="Please upload a PDF or DOCX resume."
            )

        # Limit uploads to 5 MB.
        contents = await file.read(5 * 1024 * 1024 + 1)

        if len(contents) > 5 * 1024 * 1024:
            raise HTTPException(
                status_code=413,
                detail="Resume must be 5 MB or smaller."
            )

        # Convert the uploaded file into an in-memory buffer.
        uploaded_resume = BytesIO(contents)
        uploaded_resume.name = file.filename

        # Extract resume text, including OCR when necessary.
        try:
            resume_text = extract_resume_text(uploaded_resume)

            return validate_text(
                resume_text,
                MAX_RESUME_TEXT_LENGTH,
                "Resume text"
            )

        except ValueError as error:
            raise HTTPException(
                status_code=400,
                detail=str(error)
            ) from error

    finally:
        await file.close()

# Review an uploaded PDF or DOCX resume.
@app.post("/review/resume")
async def review_resume(
    file: UploadFile = File(...),
    consent: bool = Form(False)
):

    # Require acknowledgment before sending resume data to AI.
    if not consent:
        raise HTTPException(
            status_code=403,
            detail="You must acknowledge the privacy notice before analysis."
        )

    # Validate the resume and extract its text.
    resume_text = await process_resume_upload(file)

    # Serialize the extracted resume.
    review_input = build_review_input(resume=resume_text)

    # Generate feedback using trusted resume instructions.
    ai_review = generate_ai_review(
        review_input,
        task="resume"
    )

    try:
        review = json.loads(ai_review)

    except (json.JSONDecodeError, TypeError) as error:
        raise HTTPException(
            status_code=502,
            detail="AI resume analysis failed. Please check the API configuration."
        ) from error

    return {
        "filename": file.filename,
        "review": review
    }

# Compare an uploaded resume against a job description.
@app.post("/review/job-match")
async def review_job_match(
    file: UploadFile = File(...),
    job_description: str = Form(...),
    consent: bool = Form(False)
):

    # Require acknowledgment before sending data to AI.
    if not consent:
        raise HTTPException(
            status_code=403,
            detail="You must acknowledge the privacy notice before analysis."
        )

    # Validate the job description.
    try:
        job_description = validate_text(
            job_description,
            MAX_JOB_DESCRIPTION_LENGTH,
            "job description"
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    # Validate the resume and extract its text.
    resume_text = await process_resume_upload(file)

    # Serialize both submitted documents.
    review_input = build_review_input(
        resume=resume_text,
        job_description=job_description
    )

    # Generate feedback using trusted job matching instructions.
    ai_review = generate_ai_review(
        review_input,
        review_type="job_match",
        task="job_match"
    )

    try:
        review = json.loads(ai_review)

    except (json.JSONDecodeError, TypeError) as error:
        raise HTTPException(
            status_code=502,
            detail="AI job matching analysis failed. Please try again."
        ) from error

    return {
        "filename": file.filename,
        "review": review
    }

# Export existing AI feedback as a downloadable PDF.
@app.post("/export/pdf")
def export_pdf(request: PDFExportRequest):

    # Reject empty feedback.
    if not request.review:
        raise HTTPException(
            status_code=400,
            detail="No feedback available to export."
        )

    # Generate the PDF in memory.
    pdf_data = generate_review_pdf(request.review)

    # Return the PDF as a downloadable file.
    return Response(
        content=pdf_data,
        media_type="application/pdf",
        headers={
            "Content-Disposition": 'attachment; filename="IsmailReview_Feedback.pdf"'
        }
    )