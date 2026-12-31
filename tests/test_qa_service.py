
from unittest.mock import MagicMock

import pytest

from app.services import qa_service


def test_answer_document_question_success(monkeypatch):

    mock_db = MagicMock()

    retrieved_chunks = [
        {
            "text": "Python is a programming language.",
            "metadata": {
                "document_id": 3,
                "chunk_index": 1
            },
            "distance": 0.15
        },
        {
            "text": "Python is used for AI development.",
            "metadata": {
                "document_id": 3,
                "chunk_index": 2
            },
            "distance": 0.25
        }
    ]

    monkeypatch.setattr(
        qa_service,
        "fetch_document",
        MagicMock()
    )

    mock_retrieval = MagicMock(return_value=retrieved_chunks)

    monkeypatch.setattr(
        qa_service,
        "retrieve_relevant_chunks",
        mock_retrieval
    )

    mock_generate_answer = MagicMock(
        return_value="Python is a programming language used in AI."
    )

    monkeypatch.setattr(
        qa_service,
        "generate_answer",
        mock_generate_answer
    )

    result = qa_service.answer_document_question(
        db=mock_db,
        question="What is Python?",
        document_id=3,
        user_id=1,
        top_k=2
    )

    assert result["document_id"] == 3
    assert result["question"] == "What is Python?"

    assert result["answer"] == (
        "Python is a programming language used in AI."
    )

    assert len(result["sources"]) == 2
    assert result["sources"][0]["chunk_index"] == 1

    mock_retrieval.assert_called_once_with(
        question="What is Python?",
        document_id=3,
        top_k=2
    )

    mock_generate_answer.assert_called_once_with(
        question="What is Python?",
        context=(
            "Python is a programming language.\n\n"
            "Python is used for AI development."
        )
    )


def test_answer_document_question_empty_question():

    with pytest.raises(
        ValueError,
        match="Question cannot be empty"
    ):

        qa_service.answer_document_question(
            db=MagicMock(),
            question="   ",
            document_id=3,
            user_id=1
        )


def test_answer_document_question_no_relevant_chunks(monkeypatch):

    monkeypatch.setattr(
        qa_service,
        "fetch_document",
        MagicMock()
    )

    monkeypatch.setattr(
        qa_service,
        "retrieve_relevant_chunks",
        MagicMock(return_value=[])
    )

    mock_generate_answer = MagicMock()

    monkeypatch.setattr(
        qa_service,
        "generate_answer",
        mock_generate_answer
    )

    with pytest.raises(
        ValueError,
        match="No relevant document content found"
    ):

        qa_service.answer_document_question(
            db=MagicMock(),
            question="What is Python?",
            document_id=3,
            user_id=1
        )

    mock_generate_answer.assert_not_called()


def test_answer_document_question_document_not_found(monkeypatch):

    mock_fetch_document = MagicMock(
        side_effect=ValueError("Document not found")
    )

    monkeypatch.setattr(
        qa_service,
        "fetch_document",
        mock_fetch_document
    )

    mock_retrieval = MagicMock()

    monkeypatch.setattr(
        qa_service,
        "retrieve_relevant_chunks",
        mock_retrieval
    )

    with pytest.raises(
        ValueError,
        match="Document not found"
    ):

        qa_service.answer_document_question(
            db=MagicMock(),
            question="What is Python?",
            document_id=3,
            user_id=1
        )

    mock_retrieval.assert_not_called()


def test_answer_document_question_empty_string():

    with pytest.raises(
        ValueError,
        match="Question cannot be empty"
    ):

        qa_service.answer_document_question(
            db=MagicMock(),
            question="",
            document_id=3,
            user_id=1
        )
