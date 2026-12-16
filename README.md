# IsmailReview

IsmailReview is an AI-powered writing assistant designed to provide
personalized, structured feedback on resumes, essays, activity
descriptions, and application writing.

The project's long-term goal is to develop and integrate a custom
Large Language Model (LLM) specialized in writing evaluation.

## Features

- AI-powered writing and resume analysis
- Automatic writing type classification
- Structured feedback and numerical scoring
- PDF and DOCX resume parsing
- Optical Character Recognition (OCR) for scanned PDFs
- Editable AI-generated suggestions
- Downloadable PDF feedback reports
- Resume processing consent and error handling
- Resume-to-job description matching
- AI-generated resume alignment scores
- Matching skills and missing qualification analysis
- Personalized resume tailoring recommendations
- Downloadable job matching reports

## Technology Stack

| Category | Technologies |
|----------|-------------|
| Frontend | React, Vite, Tailwind CSS |
| Backend | Python, FastAPI |
| Artificial Intelligence | OpenAI API |
| Document Processing | pypdf, python-docx |
| OCR | Tesseract, pytesseract, pypdfium2 |
| PDF Generation | ReportLab |
| Testing | pytest, ESLint |
| Version Control | Git, GitHub |

## Project Structure

- `app/` - Backend, AI integration, document processing, and tests.
- `frontend/` - React application.
- `data/` - Project data.
- `docs/` - Project documentation.
- `requirements.txt` - Python dependencies.

## Installation

### Prerequisites

- Python
- Node.js and npm
- OpenAI API key
- Tesseract OCR for scanned PDF support

### Backend Setup

Create and activate a virtual environment on Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Configure your OpenAI API key using the `OPENAI_API_KEY`
environment variable.

### OCR Setup

Install Tesseract OCR on Windows:

```powershell
winget install --id UB-Mannheim.TesseractOCR -e
```

Add the Tesseract installation directory to your PATH:

```text
C:\Program Files\Tesseract-OCR
```

Verify installation:

```powershell
tesseract --version
```

### Frontend Setup

```powershell
Set-Location frontend
npm install
```

## Running the Application

### Backend

From the project root with the virtual environment activated:

```powershell
python -m uvicorn api:app --reload --app-dir app
```

API documentation: http://127.0.0.1:8000/docs

### Frontend

In a separate terminal from the project root:

```powershell
Set-Location frontend
npm run dev
```

Application: http://localhost:5173

## Testing

Run backend tests from the project root:

```powershell
python -m pytest app -v
```

Run frontend quality checks:

```powershell
Set-Location frontend
npm run lint
npm run build
```

## Privacy

- Resume analysis requires explicit user consent.
- OCR processing occurs locally.
- Extracted resume text is sent to OpenAI for AI analysis.
- PDF feedback reports are generated in memory.
- API keys should never be committed to version control.
- Job matching requires explicit consent before sending resume text and job descriptions to OpenAI.

## AI Security and Privacy

IsmailReview implements multiple safeguards to improve
the security and reliability of AI-generated feedback.

### Input Validation

- Maximum writing submission length of 10,000 characters.
- Maximum job description length of 20,000 characters.
- Maximum extracted resume length of 50,000 characters.
- PDF and DOCX file restrictions with a 5 MB upload limit.

### Prompt Injection Protection

- Separation of trusted application instructions and user content.
- Structured JSON serialization of submitted documents.
- Allowlisted writing categories and review tasks.
- Application-level AI security instructions.

### Sensitive Information Protection

- Automatic masking of common email addresses.
- Automatic masking of common US phone number formats.
- Environment-based API credential management.
- Explicit consent before resume analysis.

### AI Output Validation

- Strict Pydantic response validation.
- Required field and data type enforcement.
- Numerical scoring constraints.
- Rejection of unexpected response fields.
- Generic error responses to limit internal information exposure.

These safeguards reduce security risks but cannot guarantee
complete protection against prompt injection or disclosure
of all personal information.

## AI Performance Benchmarking

IsmailReview includes an automated AI evaluation framework
designed to measure feedback quality and establish reproducible
performance benchmarks for future model development.

The initial benchmark evaluated 15 synthetic submissions across
six writing categories, with three repetitions per submission.

| Metric | OpenAI Baseline |
|--------|-----------------|
| Request Success Rate | 100% |
| Score-Range Agreement | 91.11% |
| Lexical Relevance | 22.71% |
| Numerical Integrity | 100% (12 eligible responses) |
| Actionability | 68.96% |
| Normalized Standard Deviation | 1.63% |

The evaluation framework includes 92 automated tests.

[View the complete benchmark report](docs/benchmark_results.md)

## Development Roadmap

- [x] Core writing review engine
- [x] OpenAI API integration
- [x] Structured AI feedback
- [x] Full resume analysis
- [x] React frontend and FastAPI backend
- [x] Downloadable PDF feedback
- [x] Scanned resume OCR support
- [X] Resume-to-job description matching
- [X] AI feedback evaluation and benchmarking
- [X] LLM security and prompt injection protection
- [ ] Custom LLM backend integration
- [ ] Custom writing review LLM development and evaluation

## Author

**Omar Ismail**

B.S. Computer Science - Artificial Intelligence Concentration  
Mathematics Minor  
North Carolina State University

