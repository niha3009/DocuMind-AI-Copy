
from sqlalchemy.orm import Session

from app.repositories.chat_repository import (
    create_chat,
    get_user_chats
)


def save_chat(
    db: Session,
    user_id: int,
    document_id: int,
    question: str,
    answer: str
):
    return create_chat(
        db=db,
        user_id=user_id,
        document_id=document_id,
        question=question,
        answer=answer
    )


def get_chat_history(
    db: Session,
    user_id: int,
    document_id: int
):
    return get_user_chats(
        db=db,
        user_id=user_id,
        document_id=document_id
    )
