
from unittest.mock import MagicMock

from app.services import vector_store_service


def test_store_embeddings_success(monkeypatch):

    mock_collection = MagicMock()

    monkeypatch.setattr(
        vector_store_service,
        "collection",
        mock_collection
    )

    chunks = [
        {
            "chunk_index": 1,
            "text": "Python is a programming language",
            "embedding": [0.1, 0.2, 0.3]
        },
        {
            "chunk_index": 2,
            "text": "FastAPI is a Python framework",
            "embedding": [0.4, 0.5, 0.6]
        }
    ]

    result = vector_store_service.store_embeddings(
        document_id=3,
        chunks=chunks
    )

    assert result == 2

    mock_collection.delete.assert_called_once_with(
        where={"document_id": 3}
    )

    mock_collection.upsert.assert_called_once()

    call_args = mock_collection.upsert.call_args.kwargs

    assert call_args["ids"] == [
        "document_3_chunk_1",
        "document_3_chunk_2"
    ]

    assert call_args["documents"] == [
        "Python is a programming language",
        "FastAPI is a Python framework"
    ]

    assert call_args["embeddings"] == [
        [0.1, 0.2, 0.3],
        [0.4, 0.5, 0.6]
    ]

    assert call_args["metadatas"] == [
        {"document_id": 3, "chunk_index": 1},
        {"document_id": 3, "chunk_index": 2}
    ]


def test_store_embeddings_empty_chunks(monkeypatch):

    mock_collection = MagicMock()

    monkeypatch.setattr(
        vector_store_service,
        "collection",
        mock_collection
    )

    result = vector_store_service.store_embeddings(
        document_id=3,
        chunks=[]
    )

    assert result == 0

    mock_collection.delete.assert_called_once_with(
        where={"document_id": 3}
    )

    mock_collection.upsert.assert_not_called()


def test_store_embeddings_deletes_previous_chunks(monkeypatch):

    mock_collection = MagicMock()

    monkeypatch.setattr(
        vector_store_service,
        "collection",
        mock_collection
    )

    chunks = [
        {
            "chunk_index": 1,
            "text": "Updated document content",
            "embedding": [0.1, 0.2, 0.3]
        }
    ]

    vector_store_service.store_embeddings(
        document_id=3,
        chunks=chunks
    )

    mock_collection.delete.assert_called_once_with(
        where={"document_id": 3}
    )

    mock_collection.upsert.assert_called_once()
