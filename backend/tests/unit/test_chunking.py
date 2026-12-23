import pytest

from app.services.rag.chunking import chunk_text


def test_empty_text_returns_no_chunks() -> None:
    assert chunk_text("   ") == []


def test_short_text_is_single_chunk() -> None:
    chunks = chunk_text("Photosynthesis converts light into energy.", chunk_size=100, overlap=10)
    assert len(chunks) == 1
    assert chunks[0].index == 0


def test_chunks_respect_size_limit() -> None:
    text = "\n\n".join(f"Paragraph {i}. " + "word " * 40 for i in range(20))
    chunks = chunk_text(text, chunk_size=300, overlap=50)
    assert len(chunks) > 1
    assert all(len(c.content) <= 300 for c in chunks)
    assert [c.index for c in chunks] == list(range(len(chunks)))


def test_unbreakable_text_is_hard_split() -> None:
    chunks = chunk_text("x" * 2500, chunk_size=1000, overlap=0)
    assert [len(c.content) for c in chunks] == [1000, 1000, 500]


@pytest.mark.parametrize(("size", "overlap"), [(0, 0), (100, 100), (100, -1)])
def test_invalid_params_raise(size: int, overlap: int) -> None:
    with pytest.raises(ValueError):
        chunk_text("hello", chunk_size=size, overlap=overlap)
