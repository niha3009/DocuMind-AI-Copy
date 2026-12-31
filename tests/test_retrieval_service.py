
from unittest.mock import MagicMock

import pytest

from app.services import retrieval_service


def test_retrieve_relevant_chunks_success(monkeypatch):

    mock_collection = MagicMock()

    mock_collection.get.return_value = {
        "ids": ["chunk_1", "chunk_2"]
    }

    mock_collection.query.return_value = {
        "documents": [[
            "Python is a programming language.",
            "FastAPI is a Python framework."
        ]],
        "metadatas": [[
            {"document_id": 3, "chunk_index": 1},
            {"document_id": 3, "chunk_index": 2}
        ]],
        "distances": [[0.15, 0.25]]
    }

    monkeypatch.setattr(
        retrieval_service,
        "collection",
        mock_collection
    )

    monkeypatch.setattr(
        retrieval_service,
        "generate_embeddings",
        lambda texts: [[0.1, 0.2, 0.3]]
    )

    result = retrieval_service.retrieve_relevant_chunks(
        question="What is Python?",
        document_id=3,
        top_k=2
    )

    assert len(result) == 2

    assert result[0]["text"] == "Python is a programming language."
    assert result[0]["metadata"]["chunk_index"] == 1
    assert result[0]["distance"] == 0.15

    mock_collection.get.assert_called_once()
    mock_collection.query.assert_called_once()


def test_retrieve_relevant_chunks_empty_question():

    with pytest.raises(ValueError, match="Question cannot be empty"):

        retrieval_service.retrieve_relevant_chunks(
            question="   ",
            document_id=3
        )


def test_retrieve_relevant_chunks_invalid_top_k():

    with pytest.raises(
        ValueError,
        match="top_k must be greater than zero"
    ):

        retrieval_service.retrieve_relevant_chunks(
            question="What is Python?",
            document_id=3,
            top_k=0
        )


def test_retrieve_relevant_chunks_no_document_chunks(monkeypatch):

    mock_collection = MagicMock()

    mock_collection.get.return_value = {
        "ids": []
    }

    monkeypatch.setattr(
        retrieval_service,
        "collection",
        mock_collection
    )

    result = retrieval_service.retrieve_relevant_chunks(
        question="What is Python?",
        document_id=3
    )

    assert result == []

    mock_collection.query.assert_not_called()


def test_retrieve_relevant_chunks_limits_top_k(monkeypatch):

    mock_collection = MagicMock()

    mock_collection.get.return_value = {
        "ids": ["chunk_1", "chunk_2"]
    }

    mock_collection.query.return_value = {
        "documents": [["Python is useful."]],
        "metadatas": [[
            {"document_id": 3, "chunk_index": 1}
        ]],
        "distances": [[0.15]]
    }

    monkeypatch.setattr(
        retrieval_service,
        "collection",
        mock_collection
    )

    monkeypatch.setattr(
        retrieval_service,
        "generate_embeddings",
        lambda texts: [[0.1, 0.2, 0.3]]
    )

    retrieval_service.retrieve_relevant_chunks(
        question="What is Python?",
        document_id=3,
        top_k=5
    )

    query_args = mock_collection.query.call_args.kwargs

    assert query_args["n_results"] == 2
