
import pytest

from iris.rag.text_chunker import (
    TextChunk,
    TextChunker,
)


def test_chunker_initialization():
    chunker = TextChunker(
        chunk_size=500,
        chunk_overlap=100,
    )

    assert chunker.chunk_size == 500
    assert chunker.chunk_overlap == 100


def test_invalid_chunk_size():
    with pytest.raises(ValueError):
        TextChunker(chunk_size=0)


def test_negative_chunk_overlap():
    with pytest.raises(ValueError):
        TextChunker(chunk_overlap=-1)


def test_overlap_equal_to_chunk_size():
    with pytest.raises(ValueError):
        TextChunker(chunk_size=100, chunk_overlap=100)


def test_small_text_creates_one_chunk():
    chunker = TextChunker(chunk_size=100, chunk_overlap=20)

    text = "IRIS is a personal AI assistant."

    chunks = chunker.chunk_text(text)

    assert len(chunks) == 1
    assert chunks[0].content == text


def test_empty_text():
    chunker = TextChunker()

    assert chunker.chunk_text("") == []
    assert chunker.chunk_text("   \n  ") == []


def test_large_text_creates_multiple_chunks():
    chunker = TextChunker(
        chunk_size=100,
        chunk_overlap=20,
    )

    text = " ".join(["IRIS intelligence"] * 30)

    chunks = chunker.chunk_text(text)

    assert len(chunks) > 1


def test_chunk_size_limit():
    chunker = TextChunker(
        chunk_size=100,
        chunk_overlap=20,
    )

    text = " ".join(["Document intelligence"] * 30)

    chunks = chunker.chunk_text(text)

    assert all(len(chunk.content) <= 100 for chunk in chunks)


def test_chunk_indexes_are_sequential():
    chunker = TextChunker(
        chunk_size=100,
        chunk_overlap=20,
    )

    text = " ".join(["IRIS assistant"] * 30)

    chunks = chunker.chunk_text(text)

    assert [
        chunk.chunk_index for chunk in chunks
    ] == list(range(len(chunks)))


def test_chunk_metadata():
    chunker = TextChunker()

    chunks = chunker.chunk_text(
        "IRIS document intelligence.",
        metadata={
            "file_name": "iris.txt",
            "file_type": "txt",
        },
    )

    assert chunks[0].metadata["file_name"] == "iris.txt"
    assert chunks[0].metadata["file_type"] == "txt"
    assert chunks[0].metadata["chunk_index"] == 0


def test_character_offsets():
    chunker = TextChunker()

    text = "Hello IRIS."

    chunks = chunker.chunk_text(text)

    chunk = chunks[0]

    assert chunk.start_char == 0
    assert chunk.end_char == len(text)
    assert text[chunk.start_char:chunk.end_char] == chunk.content


def test_preserve_paragraph_content():
    chunker = TextChunker(
        chunk_size=100,
        chunk_overlap=20,
    )

    text = (
        "First paragraph about IRIS.\n\n"
        "Second paragraph about intelligence."
    )

    chunks = chunker.chunk_text(text)

    combined = " ".join(
        chunk.content for chunk in chunks
    )

    assert "First paragraph about IRIS." in combined
    assert "Second paragraph about intelligence." in combined


def test_word_boundary_splitting():
    chunker = TextChunker(
        chunk_size=50,
        chunk_overlap=10,
    )

    text = (
        "IRIS is an intelligent personal assistant "
        "that understands documents and retrieves "
        "relevant information."
    )

    chunks = chunker.chunk_text(text)

    assert len(chunks) > 1
    assert all(chunk.content.strip() for chunk in chunks)


def test_text_type_validation():
    chunker = TextChunker()

    with pytest.raises(TypeError):
        chunker.chunk_text(123)


def test_chunk_objects():
    chunker = TextChunker()

    chunks = chunker.chunk_text("Hello IRIS.")

    assert isinstance(chunks[0], TextChunk)
