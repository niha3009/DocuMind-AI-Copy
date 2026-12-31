
from pydantic import BaseModel, ConfigDict
from datetime import datetime


class ChatResponse(BaseModel):
    id: int
    user_id: int
    document_id: int
    question: str
    answer: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
