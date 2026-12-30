
from pathlib import Path
from pypdf import PdfReader


def extract_text_from_pdf(file_path: str):

    pdf_path = Path(file_path)

    if not pdf_path.exists():
        raise FileNotFoundError("PDF file not found")

    reader = PdfReader(str(pdf_path))

    extracted_text = []

    for page_number, page in enumerate(reader.pages, start=1):

        text = page.extract_text()

        if text:
            extracted_text.append(text)

    final_text = "\n".join(extracted_text)

    if not final_text.strip():
        raise ValueError("No extractable text found in PDF")

    return final_text
