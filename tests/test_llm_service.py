
from unittest.mock import MagicMock

import pytest

from app.services import llm_service


def test_generate_answer_success(monkeypatch):

    monkeypatch.setattr(
        llm_service.settings,
        "GEMINI_API_KEY",
        "test-api-key"
    )

    monkeypatch.setattr(
        llm_service.settings,
        "GEMINI_MODEL",
        "gemini-test-model"
    )

    mock_response = MagicMock()
    mock_response.text = "Python is a programming language."

    mock_client = MagicMock()

    mock_client.models.generate_content.return_value = mock_response

    monkeypatch.setattr(
        llm_service.genai,
        "Client",
        lambda api_key: mock_client
    )

    result = llm_service.generate_answer(
        question="What is Python?",
        context="Python is a programming language."
    )

    assert result == "Python is a programming language."

    mock_client.models.generate_content.assert_called_once()


def test_generate_answer_missing_api_key(monkeypatch):

    monkeypatch.setattr(
        llm_service.settings,
        "GEMINI_API_KEY",
        ""
    )

    with pytest.raises(
        ValueError,
        match="Gemini API key is not configured"
    ):

        llm_service.generate_answer(
            question="What is Python?",
            context="Python is a programming language."
        )


def test_generate_answer_empty_question(monkeypatch):

    monkeypatch.setattr(
        llm_service.settings,
        "GEMINI_API_KEY",
        "test-api-key"
    )

    with pytest.raises(
        ValueError,
        match="Question cannot be empty"
    ):

        llm_service.generate_answer(
            question="   ",
            context="Python is a programming language."
        )


def test_generate_answer_empty_context(monkeypatch):

    monkeypatch.setattr(
        llm_service.settings,
        "GEMINI_API_KEY",
        "test-api-key"
    )

    with pytest.raises(
        ValueError,
        match="Context cannot be empty"
    ):

        llm_service.generate_answer(
            question="What is Python?",
            context="   "
        )


def test_generate_answer_empty_gemini_response(monkeypatch):

    monkeypatch.setattr(
        llm_service.settings,
        "GEMINI_API_KEY",
        "test-api-key"
    )

    mock_response = MagicMock()
    mock_response.text = None

    mock_client = MagicMock()

    mock_client.models.generate_content.return_value = mock_response

    monkeypatch.setattr(
        llm_service.genai,
        "Client",
        lambda api_key: mock_client
    )

    with pytest.raises(
        RuntimeError,
        match="Gemini returned an empty response"
    ):

        llm_service.generate_answer(
            question="What is Python?",
            context="Python is a programming language."
        )
