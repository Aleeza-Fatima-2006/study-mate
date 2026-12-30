"""A subject's chat: its messages, oldest first. One subject = one chat, so no chats table.

Access is always checked through the subject (services/subjects/service.get_subject), which
belongs to exactly one student.
"""

import uuid
from typing import Any, Literal

from sqlalchemy import CheckConstraint, ForeignKey, Index, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

ChatRole = Literal["user", "assistant"]


class ChatMessage(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "chat_messages"
    __table_args__ = (
        CheckConstraint("role IN ('user', 'assistant')", name="role_valid"),
        # Loading a chat (and its last N messages) is always "this subject, in time order".
        Index("ix_chat_messages_subject_id_created_at", "subject_id", "created_at"),
    )

    subject_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False
    )
    role: Mapped[str] = mapped_column(String(20), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    # For assistant messages: the sources (SourceRef dicts) the answer cited, so the chat can
    # show them again later. Empty for user messages.
    sources: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONB, default=list, server_default="[]", nullable=False
    )
