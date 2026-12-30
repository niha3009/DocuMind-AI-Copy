
from unittest.mock import MagicMock

import pytest

from app.services import document_service


# 1. Empty filename
def test_upload_document_empty_filename():
    db = MagicMock()

    with pytest.raises(ValueError, match="Filename cannot be empty"):
        document_service.upload_document(
            db=db,
            filename="   ",
            file_path="uploads/test.pdf",
            user_id=1
        )


# 2. Invalid file extension
def test_upload_document_invalid_extension():
    db = MagicMock()

    with pytest.raises(ValueError, match="Only PDF files are allowed"):
        document_service.upload_document(
            db=db,
            filename="test.docx",
            file_path="uploads/test.docx",
            user_id=1
        )


# 3. Empty file path
def test_upload_document_empty_file_path():
    db = MagicMock()

    with pytest.raises(ValueError, match="File path cannot be empty"):
        document_service.upload_document(
            db=db,
            filename="test.pdf",
            file_path="   ",
            user_id=1
        )


# 4. Database error during upload
def test_upload_document_database_error(monkeypatch):
    db = MagicMock()

    def mock_create_document(**kwargs):
        raise RuntimeError("Database error")

    monkeypatch.setattr(
        document_service,
        "create_document",
        mock_create_document
    )

    with pytest.raises(RuntimeError, match="Database error"):
        document_service.upload_document(
            db=db,
            filename="test.pdf",
            file_path="uploads/test.pdf",
            user_id=1
        )

    db.rollback.assert_called_once()


# 5. Fetch document with invalid ID
def test_fetch_document_invalid_id():
    db = MagicMock()

    with pytest.raises(ValueError, match="Invalid document ID"):
        document_service.fetch_document(
            db=db,
            document_id=0,
            user_id=1
        )


# 6. Fetch document that does not exist
def test_fetch_document_not_found(monkeypatch):
    db = MagicMock()

    monkeypatch.setattr(
        document_service,
        "get_document",
        lambda db, document_id, user_id: None
    )

    with pytest.raises(ValueError, match="Document not found"):
        document_service.fetch_document(
            db=db,
            document_id=3,
            user_id=1
        )


# 7. Remove document with invalid ID
def test_remove_document_invalid_id():
    db = MagicMock()

    with pytest.raises(ValueError, match="Invalid document ID"):
        document_service.remove_document(
            db=db,
            document_id=0,
            user_id=1
        )


# 8. Remove document that does not exist
def test_remove_document_not_found(monkeypatch):
    db = MagicMock()

    monkeypatch.setattr(
        document_service,
        "delete_document",
        lambda db, document_id, user_id: False
    )

    with pytest.raises(ValueError, match="Document not found"):
        document_service.remove_document(
            db=db,
            document_id=3,
            user_id=1
        )


# 9. Change status with invalid document ID
def test_change_document_status_invalid_id():
    db = MagicMock()

    with pytest.raises(ValueError, match="Invalid document ID"):
        document_service.change_document_status(
            db=db,
            document_id=0,
            status="processed",
            user_id=1
        )


# 10. Empty document status
def test_change_document_status_empty_status():
    db = MagicMock()

    with pytest.raises(ValueError, match="Document status cannot be empty"):
        document_service.change_document_status(
            db=db,
            document_id=3,
            status="",
            user_id=1
        )


# 11. Invalid document status
def test_change_document_status_invalid_status():
    db = MagicMock()

    with pytest.raises(ValueError, match="Invalid document status"):
        document_service.change_document_status(
            db=db,
            document_id=3,
            status="completed",
            user_id=1
        )


# 12. Document not found during status update
def test_change_document_status_document_not_found(monkeypatch):
    db = MagicMock()

    monkeypatch.setattr(
        document_service,
        "update_document_status",
        lambda db, document_id, status, user_id: None
    )

    with pytest.raises(ValueError, match="Document not found"):
        document_service.change_document_status(
            db=db,
            document_id=3,
            status="processed",
            user_id=1
        )
