
from sqlalchemy.orm import Session

from app.models.chat import Chat


def create_chat(
    db: Session,
    user_id: int,
    document_id: int,
    question: str,
    answer: str
):
    new_chat = Chat(
        user_id=user_id,
        document_id=document_id,
        question=question,
        answer=answer
    )

    db.add(new_chat)
    db.commit()
    db.refresh(new_chat)

    return new_chat


def get_user_chats(
    db: Session,
    user_id: int,
    document_id: int
):
    return (
        db.query(Chat)
        .filter(
            Chat.user_id == user_id,
            Chat.document_id == document_id
        )
        .order_by(Chat.created_at.desc())
        .all()
    )
