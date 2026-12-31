from pydantic import BaseModel
from pathlib import Path
from uuid import uuid4

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    UploadFile,
    File
)
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User

from app.services import document_service
from app.services.document_processing_service import process_document


router = APIRouter(
    prefix="/api/documents",
    tags=["Documents"]
)


UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


# 1. Get all documents belonging to the logged-in user
@router.get("/")
def get_documents(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return document_service.fetch_all_documents(
        db,
        current_user.id
    )


# 2. Get a document belonging to the logged-in user
@router.get("/{document_id}")
def get_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return document_service.fetch_document(
            db,
            document_id,
            current_user.id
        )

    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))


# 3. Upload PDF
@router.post("/upload")
def upload_pdf(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    try:
        content = file.file.read()
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Unable to read uploaded file"
        )
    finally:
        file.file.close()

    if len(content) > 25 * 1024 * 1024:
        raise HTTPException(
        status_code=413,
        detail="File size must not exceed 25 MB"
    )

    if not content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file"
        )

    stored_filename = f"{uuid4().hex}.pdf"
    file_path = UPLOAD_DIR / stored_filename

    try:
        file_path.write_bytes(content)

        document = document_service.upload_document(
            db=db,
            filename=file.filename,
            file_path=str(file_path),
            user_id=current_user.id
        )

        return {
            "message": "PDF uploaded successfully",
            "document_id": document.id,
            "filename": document.filename,
            "file_path": document.file_path
        }

    except Exception:
        file_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=500,
            detail="Unable to save document"
        )

# 4. Process an uploaded document
@router.post("/{document_id}/process")
def process_uploaded_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        result = process_document(
            db=db,
            document_id=document_id,
            user_id=current_user.id
        )

        return {
            "message": "Document processed successfully",
            **result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Document processing failed"
        )


# 4. Delete an owned document and its physical PDF
@router.delete("/{document_id}")
def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        document = document_service.fetch_document(
            db,
            document_id,
            current_user.id
        )

        document_path = Path(document.file_path)

        document_service.remove_document(
            db,
            document_id,
            current_user.id
        )

        document_path.unlink(missing_ok=True)

        return {
            "message": "Document and file deleted successfully",
            "document_id": document_id
        }

    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))


class DocumentStatusUpdate(BaseModel):
    status: str


# 5. Update the status of an owned document
@router.patch("/{document_id}/status")
def update_document_status(
    document_id: int,
    request: DocumentStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        document = document_service.change_document_status(
            db,
            document_id,
            request.status,
            current_user.id
        )

        return {
            "message": "Document status updated successfully",
            "document_id": document.id,
            "status": document.status
        }

    except ValueError as error:
        raise HTTPException(
            status_code=404 if str(error) == "Document not found" else 400,
            detail=str(error)
        )
