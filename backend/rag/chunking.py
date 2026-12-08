"""Split documents and logs into chunks small enough to embed."""


def chunk_text(text: str, size: int = 800, overlap: int = 100) -> list[str]:
    """Split prose into overlapping character windows.

    The overlap keeps a sentence that crosses a boundary findable from both chunks.
    """
    if overlap >= size:
        raise ValueError("overlap must be smaller than size")
    chunks, start = [], 0
    while start < len(text):
        piece = text[start:start + size].strip()
        if piece:
            chunks.append(piece)
        start += size - overlap
    return chunks


def chunk_lines(lines: list[str], lines_per_chunk: int = 30) -> list[str]:
    """Split a log by whole lines, so no log line is ever cut in half."""
    return [
        "\n".join(lines[i:i + lines_per_chunk])
        for i in range(0, len(lines), lines_per_chunk)
        if any(line.strip() for line in lines[i:i + lines_per_chunk])
    ]
