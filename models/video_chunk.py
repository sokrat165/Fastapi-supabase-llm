# src/models/video_chunk.py
from __future__ import annotations
import uuid
from typing import List
from sqlalchemy import String, Float, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from pgvector.sqlalchemy import Vector

from src.core.database import Base


class VideoChunk(Base):
    __tablename__ = "video_chunks"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        nullable=False,
    )

    video_embedding_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("video_embeddings.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    text: Mapped[str] = mapped_column(String(4000), nullable=False)
    start_time: Mapped[float] = mapped_column(Float, nullable=False)
    end_time: Mapped[float] = mapped_column(Float, nullable=False)

    embedding: Mapped[List[float]] = mapped_column(
        Vector(1024),
        nullable=False,
    )

    video_embedding: Mapped["VideoEmbedding"] = relationship(
        "VideoEmbedding",
        back_populates="chunks",
    )

    def __repr__(self) -> str:
        return f"<VideoChunk(id={self.id}, start={self.start_time}, end={self.end_time})>"