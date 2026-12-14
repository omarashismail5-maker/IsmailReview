
from io import BytesIO

import pytest
from docx import Document

import resume_parser
from resume_parser import extract_resume_text


def test_docx_extraction():
    # Create a sample Word resume in memory.
    document = Document()
    document.add_paragraph("Jane Doe")
    document.add_paragraph("Software Engineering Intern")

    table = document.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "Python"
    table.cell(0, 1).text = "SQL"

    uploaded_file = BytesIO()
    document.save(uploaded_file)
    uploaded_file.name = "resume.docx"

    # Verify that paragraphs and tables are extracted.
    text = extract_resume_text(uploaded_file)

    assert "Jane Doe" in text
    assert "Software Engineering Intern" in text
    assert "Python" in text
    assert "SQL" in text


def test_pdf_extraction(monkeypatch):
    # Simulate a two-page PDF without needing a real file.
    class FakePage:
        def __init__(self, text):
            self.text = text

        def extract_text(self):
            return self.text

    class FakeReader:
        def __init__(self, uploaded_file):
            self.pages = [
                FakePage("Jane Doe"),
                FakePage("Developed Python applications")
            ]

    monkeypatch.setattr(resume_parser, "PdfReader", FakeReader)

    uploaded_file = BytesIO(b"sample pdf")
    uploaded_file.name = "resume.pdf"

    text = extract_resume_text(uploaded_file)

    assert "Jane Doe" in text
    assert "Developed Python applications" in text


def test_empty_resume():
    # An empty Word document should raise an error.
    document = Document()
    uploaded_file = BytesIO()
    document.save(uploaded_file)
    uploaded_file.name = "empty.docx"

    with pytest.raises(ValueError, match="No readable text"):
        extract_resume_text(uploaded_file)


def test_unsupported_file():
    # Unsupported file formats should be rejected.
    uploaded_file = BytesIO(b"Sample resume")
    uploaded_file.name = "resume.txt"

    with pytest.raises(ValueError, match="Unsupported file format"):
        extract_resume_text(uploaded_file)
        
def test_corrupted_pdf():

    # Simulate an invalid PDF file.
    uploaded_file = BytesIO(b"This is not a valid PDF")
    uploaded_file.name = "corrupted.pdf"

    # Verify that the parser returns a helpful error.
    with pytest.raises(ValueError, match="This PDF could not be opened"):
        extract_resume_text(uploaded_file)


def test_corrupted_docx():

    # Simulate an invalid Word document.
    uploaded_file = BytesIO(b"This is not a valid Word document")
    uploaded_file.name = "corrupted.docx"

    # Verify that the parser returns a helpful error.
    with pytest.raises(ValueError, match="This Word document could not be opened"):
        extract_resume_text(uploaded_file)

def test_scanned_pdf_extraction(monkeypatch):

    # Simulate a scanned page without extractable text.
    class FakePage:
        def extract_text(self):
            return ""

    class FakeReader:
        def __init__(self, uploaded_file):
            self.pages = [FakePage()]

    # Simulate a PDF document for OCR processing.
    class FakeDocument:
        def __init__(self, contents):
            pass

        def close(self):
            pass

    # Simulate successful OCR extraction.
    def fake_ocr(pdf_document, page_number):
        return "Jane Doe - Software Engineer"

    monkeypatch.setattr(resume_parser, "PdfReader", FakeReader)
    monkeypatch.setattr(
        resume_parser.pdfium, "PdfDocument", FakeDocument
    )
    monkeypatch.setattr(
        resume_parser, "extract_page_with_ocr", fake_ocr
    )

    uploaded_file = BytesIO(b"scanned pdf")
    uploaded_file.name = "resume.pdf"

    text = extract_resume_text(uploaded_file)

    assert text == "Jane Doe - Software Engineer"

def test_mixed_pdf_extraction(monkeypatch):

    # Simulate digital and scanned PDF pages.
    class FakePage:
        def __init__(self, text):
            self.text = text

        def extract_text(self):
            return self.text

    class FakeReader:
        def __init__(self, uploaded_file):
            self.pages = [
                FakePage("Jane Doe"),
                FakePage(""),
                FakePage("Technical Skills")
            ]

    class FakeDocument:
        def __init__(self, contents):
            pass

        def close(self):
            pass

    # Track which pages require OCR.
    ocr_calls = []

    def fake_ocr(pdf_document, page_number):
        ocr_calls.append(page_number)
        return "Software Engineering Intern"

    monkeypatch.setattr(resume_parser, "PdfReader", FakeReader)
    monkeypatch.setattr(
        resume_parser.pdfium, "PdfDocument", FakeDocument
    )
    monkeypatch.setattr(
        resume_parser, "extract_page_with_ocr", fake_ocr
    )

    uploaded_file = BytesIO(b"mixed pdf")
    uploaded_file.name = "resume.pdf"

    text = extract_resume_text(uploaded_file)

    # Verify the original page order is preserved.
    assert text == (
        "Jane Doe\n"
        "Software Engineering Intern\n"
        "Technical Skills"
    )

    # Verify OCR was only called on the second page.
    assert ocr_calls == [1]

@pytest.mark.parametrize(
    "exception, expected_message",
    [
        (
            resume_parser.pytesseract.TesseractNotFoundError(),
            "OCR is unavailable"
        ),
        (
            RuntimeError("OCR timeout"),
            "OCR processing failed or timed out"
        )
    ]
)

def test_ocr_errors(monkeypatch, exception, expected_message):

    # Simulate a scanned PDF page.
    class FakePage:
        def extract_text(self):
            return ""

    class FakeReader:
        def __init__(self, uploaded_file):
            self.pages = [FakePage()]

    class FakeDocument:
        def __init__(self, contents):
            pass

        def close(self):
            pass

    # Simulate an OCR failure.
    def fake_ocr(pdf_document, page_number):
        raise exception

    monkeypatch.setattr(resume_parser, "PdfReader", FakeReader)
    monkeypatch.setattr(
        resume_parser.pdfium, "PdfDocument", FakeDocument
    )
    monkeypatch.setattr(
        resume_parser, "extract_page_with_ocr", fake_ocr
    )

    uploaded_file = BytesIO(b"scanned pdf")
    uploaded_file.name = "resume.pdf"

    # Verify the appropriate error message is returned.
    with pytest.raises(ValueError, match=expected_message):
        extract_resume_text(uploaded_file)