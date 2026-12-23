"""Embedding provider abstraction.

Claude does not provide an embeddings endpoint, so embeddings come from a separate
provider. The choice is still open (docs/adr/0004-embedding-provider.md). Code
depends only on the `Embedder` protocol; add a concrete class + a branch in
`get_embedder()` when the provider is decided.
"""

import hashlib
import math
from functools import lru_cache
from typing import Literal, Protocol

from app.core.config import get_settings

InputType = Literal["document", "query"]


class Embedder(Protocol):
    dim: int

    async def embed(self, texts: list[str], *, input_type: InputType) -> list[list[float]]:
        """Return one L2-normalised vector of length `dim` per input text."""
        ...


class FakeEmbedder:
    """Deterministic hash-based vectors. For local dev and tests ONLY: no semantics."""

    def __init__(self, dim: int) -> None:
        self.dim = dim

    async def embed(self, texts: list[str], *, input_type: InputType) -> list[list[float]]:
        return [self._vector(t) for t in texts]

    def _vector(self, text: str) -> list[float]:
        values: list[float] = []
        counter = 0
        while len(values) < self.dim:
            digest = hashlib.sha256(f"{counter}:{text}".encode()).digest()
            values.extend((b - 127.5) / 127.5 for b in digest)
            counter += 1
        values = values[: self.dim]
        norm = math.sqrt(sum(v * v for v in values)) or 1.0
        return [v / norm for v in values]


@lru_cache
def get_embedder() -> Embedder:
    settings = get_settings()
    match settings.embedding_provider:
        case "fake":
            return FakeEmbedder(settings.embedding_dim)
    raise ValueError(f"Unknown embedding provider: {settings.embedding_provider}")
