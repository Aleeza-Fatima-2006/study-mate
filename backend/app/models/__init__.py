"""Import every model here so Alembic autogenerate sees the full metadata."""

from app.models.base import Base
from app.models.chat import ChatMessage
from app.models.document import Chunk, Document
from app.models.subject import Subject
from app.models.user import User

__all__ = ["Base", "ChatMessage", "Chunk", "Document", "Subject", "User"]
