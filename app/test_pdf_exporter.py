"""Tests for IsmailReview PDF generation."""

from pdf_exporter import generate_review_pdf


SAMPLE_REVIEW = {
    "overall_impression": "A strong resume with room for improvement.",
    "strengths": [
        "Clear organization.",
        "Strong technical skills."
    ],
    "weaknesses": [
        "Limited measurable achievements."
    ],
    "why_it_matters": "Employers value measurable results.",
    "suggested_improvements": [
        "Include specific performance metrics.",
        "Use stronger action verbs."
    ],
    "improved_version": "Improved system efficiency by 25%.",
    "score": 8
}

def test_generate_review_pdf():

    pdf_data = generate_review_pdf(SAMPLE_REVIEW)

    assert isinstance(pdf_data, bytes)
    assert pdf_data.startswith(b"%PDF-")
    assert pdf_data.rstrip().endswith(b"%%EOF")

def test_generate_pdf_missing_sections():

    review = {
        "overall_impression": "A well-written response.",
        "score": 7
    }

    pdf_data = generate_review_pdf(review)

    assert isinstance(pdf_data, bytes)
    assert pdf_data.startswith(b"%PDF-")

def test_generate_pdf_special_characters():

    review = {
        "overall_impression": "Experience in R&D and C++.",
        "strengths": [
            "Improved efficiency by > 20%.",
            "Reduced processing time to < 5 seconds."
        ],
        "score": 9
    }

    pdf_data = generate_review_pdf(review)

    assert isinstance(pdf_data, bytes)
    assert pdf_data.startswith(b"%PDF-")

def test_generate_pdf_empty_review():

    pdf_data = generate_review_pdf({})

    assert isinstance(pdf_data, bytes)
    assert pdf_data.startswith(b"%PDF-")