
from unittest.mock import MagicMock

from app.services import chat_service


def test_save_chat_success(monkeypatch):

    mock_db = MagicMock()

    expected_chat = {
        "id": 1,
        "user_id": 1,
        "document_id": 3,
        "question": "What is Python?",
        "answer": "Python is a programming language."
    }

    mock_create_chat = MagicMock(return_value=expected_chat)

    monkeypatch.setattr(
        chat_service,
        "create_chat",
        mock_create_chat
    )

    result = chat_service.save_chat(
        db=mock_db,
        user_id=1,
        document_id=3,
        question="What is Python?",
        answer="Python is a programming language."
    )

    assert result == expected_chat

    mock_create_chat.assert_called_once_with(
        db=mock_db,
        user_id=1,
        document_id=3,
        question="What is Python?",
        answer="Python is a programming language."
    )


def test_get_chat_history_success(monkeypatch):

    mock_db = MagicMock()

    expected_history = [
        {
            "id": 1,
            "user_id": 1,
            "document_id": 3,
            "question": "What is Python?",
            "answer": "Python is a programming language."
        },
        {
            "id": 2,
            "user_id": 1,
            "document_id": 3,
            "question": "What is FastAPI?",
            "answer": "FastAPI is a Python framework."
        }
    ]

    mock_get_user_chats = MagicMock(
        return_value=expected_history
    )

    monkeypatch.setattr(
        chat_service,
        "get_user_chats",
        mock_get_user_chats
    )

    result = chat_service.get_chat_history(
        db=mock_db,
        user_id=1,
        document_id=3
    )

    assert result == expected_history
    assert len(result) == 2

    mock_get_user_chats.assert_called_once_with(
        db=mock_db,
        user_id=1,
        document_id=3
    )


def test_get_chat_history_empty(monkeypatch):

    mock_db = MagicMock()

    monkeypatch.setattr(
        chat_service,
        "get_user_chats",
        MagicMock(return_value=[])
    )

    result = chat_service.get_chat_history(
        db=mock_db,
        user_id=1,
        document_id=3
    )

    assert result == []
