import pytest

from rag.chunking import chunk_lines, chunk_text


def test_chunk_text_overlaps():
    chunks = chunk_text("a" * 2000, size=800, overlap=100)
    assert len(chunks) == 3
    assert all(len(c) <= 800 for c in chunks)


def test_chunk_text_keeps_overlap_content():
    text = "".join(str(i % 10) for i in range(1000))
    first, second = chunk_text(text, size=500, overlap=100)[:2]
    assert first[-100:] == second[:100]


def test_chunk_text_rejects_bad_overlap():
    with pytest.raises(ValueError):
        chunk_text("abc", size=100, overlap=100)


def test_chunk_lines_keeps_whole_lines():
    lines = [f"line {i}" for i in range(65)]
    chunks = chunk_lines(lines, lines_per_chunk=30)
    assert len(chunks) == 3
    assert chunks[0].splitlines()[0] == "line 0"
    assert chunks[-1].splitlines() == [f"line {i}" for i in range(60, 65)]


def test_chunk_lines_skips_empty_chunks():
    assert chunk_lines(["", "  "], lines_per_chunk=30) == []
