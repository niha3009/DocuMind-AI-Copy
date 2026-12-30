
import numpy as np
import pytest

from app.services import embedding_service


class MockEmbeddingModel:

    def encode(self, texts, convert_to_numpy, normalize_embeddings):

        assert convert_to_numpy is True
        assert normalize_embeddings is True

        return np.array([
            [0.1, 0.2, 0.3]
            for _ in texts
        ])


def test_generate_embeddings_success(monkeypatch):

    monkeypatch.setattr(
        embedding_service,
        "get_embedding_model",
        lambda: MockEmbeddingModel()
    )

    texts = [
        "Python is a programming language",
        "FastAPI is a Python framework"
    ]

    result = embedding_service.generate_embeddings(texts)

    assert len(result) == 2
    assert result[0] == [0.1, 0.2, 0.3]
    assert result[1] == [0.1, 0.2, 0.3]


def test_generate_embeddings_empty_input():

    result = embedding_service.generate_embeddings([])

    assert result == []


def test_get_embedding_model_is_cached(monkeypatch):

    calls = []

    def mock_model_loader(model_name):
        calls.append(model_name)
        return MockEmbeddingModel()

    monkeypatch.setattr(
        embedding_service,
        "SentenceTransformer",
        mock_model_loader
    )

    embedding_service.get_embedding_model.cache_clear()

    first_model = embedding_service.get_embedding_model()
    second_model = embedding_service.get_embedding_model()

    assert first_model is second_model
    assert len(calls) == 1
    assert calls[0] == embedding_service.MODEL_NAME

    embedding_service.get_embedding_model.cache_clear()
