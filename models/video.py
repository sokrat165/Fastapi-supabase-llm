# src/models/video.py
from __future__ import annotations
from beanie import Document, PydanticObjectId
from pydantic import Field
from typing import List, Optional
from datetime import datetime

from schemas.chunk import ChunkEmbeddingBase   # Reuse the base for consistency


class ChunkEmbedding(ChunkEmbeddingBase):
    """Embedded sub-document (no need for separate _id here)."""
    pass


# class VideoEmbedding(Document):
#     """Main MongoDB document for video embeddings."""
#     user_id: PydanticObjectId = Field(..., description="Reference to users collection")
#     url: str
#     title: Optional[str] = None
#     author: Optional[str] = None
#     avg_embedding: Optional[List[float]] = None
#     chunks: List[ChunkEmbedding] = Field(default_factory=list)

#     created_at: datetime = Field(default_factory=datetime.utcnow)
#     updated_at: datetime = Field(default_factory=datetime.utcnow)

#     class Settings:
#         name = "video_embeddings"
#         # Optional: add indexes for faster queries
#         indexes = [
#             "url",                    # unique per video?
#             "user_id",
#             [("avg_embedding", "vector cosine")],  # if using Atlas Vector Search
#         ]

#     def model_post_init(self, __context) -> None:
#         """Auto-update timestamp on changes."""
#         self.updated_at = datetime.utcnow()