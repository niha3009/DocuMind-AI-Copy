
from sqlalchemy.orm import Session
from unittest.mock import MagicMock

import pytest

from app.services import document_service

from app.repositories.document_repository import (
    create_document,
    get_document,
    get_all_documents,
    delete_document,
    update_document_status
)


def upload_document(
    db: Session,
    filename: str,
    file_path: str,
    user_id: int
):
    if not filename or not filename.strip():
        raise ValueError("Filename cannot be empty")

    if not filename.lower().endswith(".pdf"):
        raise ValueError("Only PDF files are allowed")

    if not file_path or not file_path.strip():
        raise ValueError("File path cannot be empty")

    try:
        return create_document(
            db=db,
            filename=filename,
            file_path=file_path,
            user_id=user_id
        )
    except Exception:
        db.rollback()
        raise


def fetch_document(db: Session, document_id: int, user_id: int):
    if document_id <= 0:
        raise ValueError("Invalid document ID")

    document = get_document(db, document_id, user_id)

    if not document:
        raise ValueError("Document not found")

    return document


def fetch_all_documents(db: Session, user_id: int):
    return get_all_documents(db, user_id)


def remove_document(db: Session, document_id: int, user_id: int):
    if document_id <= 0:
        raise ValueError("Invalid document ID")

    deleted = delete_document(db, document_id, user_id)

    if not deleted:
        raise ValueError("Document not found")

    return True


def change_document_status(
    db: Session,
    document_id: int,
    status: str,
    user_id: int
):
    if document_id <= 0:
        raise ValueError("Invalid document ID")

    allowed_statuses = ["uploaded", "processing", "processed", "failed"]

    if not status:
        raise ValueError("Document status cannot be empty")

    status = status.strip().lower()

    if status not in allowed_statuses:
        raise ValueError("Invalid document status")

    document = update_document_status(
        db,
        document_id,
        status,
        user_id
    )

    if not document:
        raise ValueError("Document not found")

    return document