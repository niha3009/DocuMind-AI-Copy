import pytest
from types import SimpleNamespace

from app.services import document_processing_service as processing_service


def test_process_document(monkeypatch):
    fake_document = SimpleNamespace(
        filename="sample.pdf",
        file_path="uploads/sample.pdf"
    )

    status_updates = []

    monkeypatch.setattr(
        processing_service,
        "fetch_document",
        lambda db, document_id, user_id: fake_document
    )

    monkeypatch.setattr(
        processing_service,
        "change_document_status",
        lambda db, document_id, status, user_id: status_updates.append(status)
    )

    monkeypatch.setattr(
        processing_service,
        "extract_text_from_pdf",
        lambda file_path: "This is sample PDF content."
    )

    monkeypatch.setattr(
        processing_service,
        "split_text_into_chunks",
        lambda text: [
            {"chunk_index": 0, "text": "This is sample"},
            {"chunk_index": 1, "text": "PDF content."}
        ]
    )

    monkeypatch.setattr(
        processing_service,
        "generate_embeddings",
        lambda texts: [[0.1, 0.2], [0.3, 0.4]]
    )

    monkeypatch.setattr(
        processing_service,
        "store_embeddings",
        lambda document_id, chunks: len(chunks)
    )

    result = processing_service.process_document(
        db=None,
        document_id=3,
        user_id=3
    )

    assert result["document_id"] == 3
    assert result["filename"] == "sample.pdf"
    assert result["total_chunks"] == 2
    assert result["stored_chunks"] == 2
    assert status_updates == ["processing", "processed"]


def test_process_document_failure(monkeypatch):
    fake_document = SimpleNamespace(
        filename="sample.pdf",
        file_path="uploads/sample.pdf"
    )

    status_updates = []

    monkeypatch.setattr(
        processing_service,
        "fetch_document",
        lambda db, document_id, user_id: fake_document
    )

    monkeypatch.setattr(
        processing_service,
        "change_document_status",
        lambda db, document_id, status, user_id: status_updates.append(status)
    )

    def fake_extraction(file_path):
        raise ValueError("PDF extraction failed")

    monkeypatch.setattr(
        processing_service,
        "extract_text_from_pdf",
        fake_extraction
    )

    with pytest.raises(ValueError,match="PDF extraction failed"):
        processing_service.process_document(
        db=None,
        document_id=3,
        user_id=3
    )

    assert status_updates == ["processing", "failed"]
