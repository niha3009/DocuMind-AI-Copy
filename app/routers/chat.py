
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.models.user import User

from app.schemas.chat import ChatResponse

from app.services.chat_service import get_chat_history


router = APIRouter(
    prefix="/chats",
    tags=["Chat History"]
)


# Get conversation history for a document
@router.get(
    "/{document_id}",
    response_model=list[ChatResponse]
)
def get_history(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_chat_history(
        db=db,
        user_id=current_user.id,
        document_id=document_id
    )
