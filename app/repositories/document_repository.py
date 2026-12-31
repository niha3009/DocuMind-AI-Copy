
from sqlalchemy.orm import Session

from app.models.document import Document


def create_document(
    db: Session,
    filename: str,
    file_path: str,
    user_id: int
):
    document = Document(
        filename=filename,
        file_path=file_path,
        user_id=user_id
    )

    try:
        db.add(document)
        db.commit()
        db.refresh(document)
        return document

    except Exception:
        db.rollback()
        raise


def get_document(db: Session, document_id: int, user_id: int):

    return (
        db.query(Document)
        .filter(
            Document.id == document_id,
            Document.user_id == user_id
        )
        .first()
    )


def get_all_documents(db: Session, user_id: int):

    return (
        db.query(Document)
        .filter(Document.user_id == user_id)
        .all()
    )


def delete_document(db: Session, document_id: int, user_id: int):

    document = get_document(db, document_id, user_id)

    if document:
        try:
            db.delete(document)
            db.commit()
            return True

        except Exception:
            db.rollback()
            raise

    return False


def update_document_status(
    db: Session,
    document_id: int,
    status: str,
    user_id: int
):

    document = get_document(db, document_id, user_id)

    if document:
        try:
            document.status = status
            db.commit()
            db.refresh(document)
            return document

        except Exception:
            db.rollback()
            raise

    return None
