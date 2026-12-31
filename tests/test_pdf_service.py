
import pytest

from pypdf import PdfWriter

from app.services.pdf_service import extract_text_from_pdf


def create_test_pdf(file_path, page_texts):
    writer = PdfWriter()

    for text in page_texts:
        page = writer.add_blank_page(width=300, height=300)

        if text:
            from pypdf.generic import (
                DictionaryObject,
                NameObject,
                DecodedStreamObject
            )

            stream = DecodedStreamObject()
            stream.set_data(
                f"BT /F1 12 Tf 50 200 Td ({text}) Tj ET".encode()
            )

            font = DictionaryObject()
            font.update({
                NameObject("/Type"): NameObject("/Font"),
                NameObject("/Subtype"): NameObject("/Type1"),
                NameObject("/BaseFont"): NameObject("/Helvetica")
            })

            resources = DictionaryObject()
            resources.update({
                NameObject("/Font"): DictionaryObject({
                    NameObject("/F1"): font
                })
            })

            page[NameObject("/Resources")] = resources
            page[NameObject("/Contents")] = stream

    with open(file_path, "wb") as pdf_file:
        writer.write(pdf_file)


def test_extract_text_from_pdf(tmp_path):
    pdf_path = tmp_path / "sample.pdf"

    create_test_pdf(pdf_path, ["Hello DocuMind AI"])

    result = extract_text_from_pdf(str(pdf_path))

    assert "Hello DocuMind AI" in result


def test_pdf_file_not_found(tmp_path):
    pdf_path = tmp_path / "missing.pdf"

    with pytest.raises(FileNotFoundError, match="PDF file not found"):
        extract_text_from_pdf(str(pdf_path))


def test_empty_pdf(tmp_path):
    pdf_path = tmp_path / "empty.pdf"

    create_test_pdf(pdf_path, [""])

    with pytest.raises(ValueError, match="No extractable text found"):
        extract_text_from_pdf(str(pdf_path))


def test_multiple_pdf_pages(tmp_path):
    pdf_path = tmp_path / "multiple.pdf"

    create_test_pdf(
        pdf_path,
        ["First page content", "Second page content"]
    )

    result = extract_text_from_pdf(str(pdf_path))

    assert "First page content" in result
    assert "Second page content" in result


def test_pdf_with_empty_page(tmp_path):
    pdf_path = tmp_path / "mixed.pdf"

    create_test_pdf(
        pdf_path,
        ["First page content", "", "Third page content"]
    )

    result = extract_text_from_pdf(str(pdf_path))

    assert "First page content" in result
    assert "Third page content" in result
