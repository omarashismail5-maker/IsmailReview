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

    elements.append(
        Paragraph("IsmailReview - AI Feedback Report", styles["Title"])
    )

    elements.append(Spacer(1, 20))

    score = review.get("score", "N/A")

    elements.append(
        Paragraph(f"Overall Score: {escape(str(score))}/10", styles["Heading2"])
    )

    elements.append(Spacer(1, 15))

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