"""Import every model here so Alembic autogenerate sees the full metadata."""

from app.models.base import Base
from app.models.document import Chunk, Document

__all__ = ["Base", "Chunk", "Document"]
