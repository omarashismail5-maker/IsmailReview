from pathlib import Path
from pypdf import PdfReader
from docx import Document

import pypdfium2 as pdfium
import pytesseract

def extract_page_with_ocr(pdf_document, page_number):
    """Extract text from a scanned PDF page using OCR."""

    page = pdf_document[page_number]

    try:
        # Render the PDF page as a high-resolution image.
        bitmap = page.render(scale=3)

        try:
            image = bitmap.to_pil()

            try:
                # Extract text using Tesseract.
                text = pytesseract.image_to_string(
                    image,
                    lang="eng",
                    timeout=15
                )

                return text.strip()

            finally:
                image.close()

        finally:
            bitmap.close()

    finally:
        page.close()

def extract_resume_text(uploaded_file):

    extension = Path(uploaded_file.name).suffix.lower()
    uploaded_file.seek(0)

    if extension == ".pdf":

        pdf_document = None

        try:
            reader = PdfReader(uploaded_file)
            extracted_pages = []

            for page_number, page in enumerate(reader.pages):

                # Attempt standard PDF text extraction.
                page_text = page.extract_text() or ""

                # Fall back to OCR if the page has no readable text.
                if not page_text.strip():

                    if pdf_document is None:
                        uploaded_file.seek(0)
                        pdf_document = pdfium.PdfDocument(
                            uploaded_file.read()
                        )

                    page_text = extract_page_with_ocr(
                        pdf_document,
                        page_number
                    )

                extracted_pages.append(page_text)

            # Combine all extracted pages in their original order.
            text = "\n".join(extracted_pages)

        except pytesseract.TesseractNotFoundError as e:
            raise ValueError(
                "OCR is unavailable. Please check the "
                "Tesseract installation."
            ) from e

        except RuntimeError as e:
            raise ValueError(
                "OCR processing failed or timed out."
            ) from e

        except Exception as e:
            raise ValueError(
                "This PDF could not be opened. "
                "Please upload a valid PDF file."
            ) from e

        finally:
            if pdf_document is not None:
                pdf_document.close()
            
    elif extension == ".docx":

        try:
            document = Document(uploaded_file)

            paragraphs = [
                paragraph.text
                for paragraph in document.paragraphs
                if paragraph.text.strip()
            ]

            for table in document.tables:
                for row in table.rows:
                    row_text = " | ".join(
                        cell.text.strip()
                        for cell in row.cells
                        if cell.text.strip()
                    )

                    if row_text:
                        paragraphs.append(row_text)

            text = "\n".join(paragraphs)

        except Exception as e:
            raise ValueError(
                "This Word document could not be opened. "
                "Please upload a valid DOCX file."
            ) from e

    else:
        raise ValueError("Unsupported file format.")

    if not text.strip():
        raise ValueError("No readable text found in the resume.")

    return text.strip()