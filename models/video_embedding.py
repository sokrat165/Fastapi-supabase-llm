# src/models/video_embedding.py
from __future__ import annotations
import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy import String, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from pgvector.sqlalchemy import Vector

from src.core.database import Base


class VideoEmbedding(Base):
    __tablename__ = "video_embeddings"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        nullable=False,
        index=True,
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    url: Mapped[str] = mapped_column(String(500), nullable=False, index=True)
    title: Mapped[Optional[str]] = mapped_column(String(300), nullable=True)
    author: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)

    avg_embedding: Mapped[Optional[List[float]]] = mapped_column(
        Vector(1024),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )

    chunks: Mapped[List["VideoChunk"]] = relationship(
        "VideoChunk",
        back_populates="video_embedding",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    user: Mapped["User"] = relationship(
        "User",
        back_populates="video_embeddings",
    )

    def __repr__(self) -> str:
        return f"<VideoEmbedding(id={self.id}, url={self.url})>"