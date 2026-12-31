
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User

from app.services.qa_service import answer_document_question
from app.services.chat_service import save_chat


router = APIRouter(
    prefix="/api/documents",
    tags=["Document Q&A"]
)


class AskQuestionRequest(BaseModel):
    question: str = Field(min_length=1)
    top_k: int = Field(default=3, ge=1, le=10)


@router.post("/{document_id}/ask")
def ask_document_question(
    document_id: int,
    request: AskQuestionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        # Step 1: Generate answer after verifying ownership
        result = answer_document_question(
            db=db,
            question=request.question,
            document_id=document_id,
            user_id=current_user.id,
            top_k=request.top_k
        )

        # Step 2: Save question and answer in MySQL
        saved_chat = save_chat(
            db=db,
            user_id=current_user.id,
            document_id=document_id,
            question=request.question,
            answer=result["answer"]
        )

        # Step 3: Include chat ID in API response
        result["chat_id"] = saved_chat.id

        return result

    except ValueError as error:
        status_code = (
            404 if str(error) == "Document not found"
            else 400
        )

        raise HTTPException(
            status_code=status_code,
            detail=str(error)
        )
