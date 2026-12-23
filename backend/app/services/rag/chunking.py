"""Text chunking. Pure functions, no I/O: easy to unit test and swap.

Baseline strategy: recursive split on paragraph -> line -> sentence -> word
boundaries, then pack pieces into chunks of <= chunk_size characters with overlap.
Swap for token-aware / semantic / structure-aware chunking later (see rag.md).
"""

from dataclasses import dataclass

_SEPARATORS = ("\n\n", "\n", ". ", " ")


@dataclass(frozen=True, slots=True)
class TextChunk:
    index: int
    content: str


def _split(text: str, size: int, separators: tuple[str, ...]) -> list[str]:
    if len(text) <= size:
        return [text]
    if not separators:
        return [text[i : i + size] for i in range(0, len(text), size)]
    sep, rest = separators[0], separators[1:]
    parts = text.split(sep)
    if len(parts) == 1:
        return _split(text, size, rest)
    pieces: list[str] = []
    for i, part in enumerate(parts):
        piece = part + (sep if i < len(parts) - 1 else "")
        pieces.extend(_split(piece, size, rest) if len(piece) > size else [piece])
    return pieces


def chunk_text(text: str, *, chunk_size: int = 1000, overlap: int = 150) -> list[TextChunk]:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    if not 0 <= overlap < chunk_size:
        raise ValueError("overlap must be in [0, chunk_size)")

    text = text.strip()
    if not text:
        return []

    chunks: list[str] = []
    current = ""
    for piece in _split(text, chunk_size, _SEPARATORS):
        if current and len(current) + len(piece) > chunk_size:
            chunks.append(current.strip())
            tail = current[-overlap:] if overlap else ""
            current = tail + piece if len(tail) + len(piece) <= chunk_size else piece
        else:
            current += piece
    if current.strip():
        chunks.append(current.strip())

    return [TextChunk(index=i, content=c) for i, c in enumerate(chunks) if c]
