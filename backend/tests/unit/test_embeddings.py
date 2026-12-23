import math

from app.services.rag.embeddings import FakeEmbedder


async def test_fake_embedder_is_deterministic_and_normalised() -> None:
    embedder = FakeEmbedder(dim=64)
    [a1], [a2], [b] = (
        await embedder.embed(["alpha"], input_type="document"),
        await embedder.embed(["alpha"], input_type="query"),
        await embedder.embed(["beta"], input_type="document"),
    )
    assert a1 == a2
    assert a1 != b
    assert len(a1) == 64
    assert math.isclose(math.sqrt(sum(v * v for v in a1)), 1.0, rel_tol=1e-9)
