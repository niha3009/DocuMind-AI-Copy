from unittest.mock import MagicMock

import pytest

from app.services import document_service
import pytest

from app.services.chunking_service import split_text_into_chunks


def test_normal_chunking():
    text = "A" * 2500

    chunks = split_text_into_chunks(
        text,
        chunk_size=1000,
        chunk_overlap=150
    )

    assert len(chunks) == 3
    assert chunks[0]["chunk_index"] == 1
    assert chunks[1]["chunk_index"] == 2
    assert chunks[2]["chunk_index"] == 3


def test_chunk_overlap():
    text = "A" * 2000

    chunks = split_text_into_chunks(
        text,
        chunk_size=1000,
        chunk_overlap=150
    )

    assert chunks[0]["text"][-150:] == chunks[1]["text"][:150]


def test_empty_text():
    chunks = split_text_into_chunks("")

    assert chunks == []


def test_whitespace_text():
    chunks = split_text_into_chunks("     ")

    assert chunks == []


def test_invalid_chunk_size():
    with pytest.raises(ValueError, match="Chunk size must be positive"):
        split_text_into_chunks(
            "Sample text",
            chunk_size=0
        )


def test_negative_overlap():
    with pytest.raises(ValueError, match="Chunk overlap"):
        split_text_into_chunks(
            "Sample text",
            chunk_size=100,
            chunk_overlap=-1
        )


def test_overlap_equal_to_chunk_size():
    with pytest.raises(ValueError, match="Chunk overlap"):
        split_text_into_chunks(
            "Sample text",
            chunk_size=100,
            chunk_overlap=100
        )