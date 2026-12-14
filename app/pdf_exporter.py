"""Functions for exporting IsmailReview feedback as a PDF."""

from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)

def generate_review_pdf(review: dict) -> bytes:
    """Generate an in-memory PDF containing structured AI feedback."""

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=50,
        leftMargin=50,
        topMargin=50,
        bottomMargin=50
    )

    styles = getSampleStyleSheet()
    styles["Heading2"].keepWithNext = True
    elements = []

    # Determine whether this is a job matching report.
    is_job_match = "match_score" in review

    # Select the appropriate report title.
    title = (
        "IsmailReview - Job Matching Report"
        if is_job_match
        else "IsmailReview - AI Feedback Report"
    )

    elements.append(
        Paragraph(title, styles["Title"])
    )

    elements.append(Spacer(1, 20))

    # Display the appropriate score and scale.
    if is_job_match:
        score = review.get("match_score", "N/A")
        score_text = f"Match Score: {escape(str(score))}/100"
    else:
        score = review.get("score", "N/A")
        score_text = f"Overall Score: {escape(str(score))}/10"

    elements.append(
        Paragraph(score_text, styles["Heading2"])
    )

    elements.append(Spacer(1, 15))

    # Select the appropriate feedback sections.
    if is_job_match:
        sections = [
            ("overall_alignment", "Overall Alignment"),
            ("matching_skills", "Matching Skills"),
            ("relevant_experience", "Relevant Experience"),
            ("missing_qualifications", "Missing Qualifications"),
            ("suggested_improvements", "Suggested Improvements"),
            ("tailored_bullet", "Tailored Resume Bullet")
          ]

    else:
        sections = [
            ("overall_impression", "Overall Impression"),
            ("strengths", "Strengths"),
            ("weaknesses", "Weaknesses"),
            ("why_it_matters", "Why It Matters"),
            ("suggested_improvements", "Suggested Improvements"),
            ("improved_version", "Improved Version")
        ]

    for key, heading in sections:

        content = review.get(key)

        if not content:
            continue

        elements.append(
            Paragraph(heading, styles["Heading2"])
        )

        if isinstance(content, list):
            for item in content:
                elements.append(
                    Paragraph(
                        escape(str(item)),
                        styles["BodyText"],
                        bulletText="•"
                    )
                )

        else:
            elements.append(
                Paragraph(escape(str(content)), styles["BodyText"])
            )

        elements.append(Spacer(1, 12))
    
    document.build(elements)

    pdf_data = buffer.getvalue()

    buffer.close()

    return pdf_data