# # src/schemas/video_embedding.py
# from pydantic import BaseModel, Field, ConfigDict
# from typing import List, Optional
# from datetime import datetime
# from uuid import UUID  # if you use UUID for user_id in some places, otherwise keep str/ObjectId

# from src.schemas.chunk import ChunkEmbeddingCreate, ChunkEmbeddingRead


# class VideoEmbeddingBase(BaseModel):
#     """Shared fields between create/read/update."""
#     url: str = Field(..., min_length=10, description="Original video URL (YouTube, etc.)")
#     title: Optional[str] = Field(None, max_length=300, description="Video title")
#     author: Optional[str] = Field(None, max_length=200, description="Channel / uploader name")
#     avg_embedding: Optional[List[float]] = Field(
#         None, description="Average embedding of all chunks (for whole-video similarity)"
#     )


# class VideoEmbeddingCreate(VideoEmbeddingBase):
#     """Schema for creating a new video embedding record."""
#     chunks: List[ChunkEmbeddingCreate] = Field(
#         default_factory=list,
#         description="List of transcript chunks with their embeddings"
#     )


# class VideoEmbeddingRead(VideoEmbeddingBase):
#     """Response schema when returning a stored video embedding."""
#     id: str = Field(..., description="MongoDB ObjectId as string")
#     user_id: str = Field(..., description="Owner's user ID (ObjectId as string)")
#     created_at: datetime = Field(..., description="When the embedding was created")
#     updated_at: Optional[datetime] = Field(None, description="Last update time")

#     chunks: List[ChunkEmbeddingRead] = Field(
#         ..., description="Embedded chunks with text & vectors"
#     )

#     model_config = ConfigDict(
#         from_attributes=True,          # ORM / Beanie mode
#         populate_by_name=True,
#         json_encoders={
#             datetime: lambda v: v.isoformat(),
#             # UUID: str   # uncomment if you ever switch user_id to UUID
#         },
#         exclude_none=True,             # Cleaner JSON output
#     )


# class VideoEmbeddingUpdate(BaseModel):
#     """Partial update schema (PATCH style)."""
#     title: Optional[str] = Field(None, max_length=300)
#     author: Optional[str] = Field(None, max_length=200)
#     avg_embedding: Optional[List[float]] = None
#     chunks: Optional[List[ChunkEmbeddingCreate]] = None  # replace whole list

#     model_config = ConfigDict(extra="forbid")  # Prevent unknown fields



# src/schemas/video_embedding.py
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
from datetime import datetime
from uuid import UUID

from src.schemas.chunk import ChunkEmbeddingCreate, ChunkEmbeddingRead


class VideoEmbeddingBase(BaseModel):
    url: str = Field(..., min_length=10)
    title: Optional[str] = Field(None, max_length=300)
    author: Optional[str] = Field(None, max_length=200)
    avg_embedding: Optional[List[float]] = None


class VideoEmbeddingCreate(VideoEmbeddingBase):
    chunks: List[ChunkEmbeddingCreate] = Field(default_factory=list)


class VideoEmbeddingRead(VideoEmbeddingBase):
    id: UUID
    user_id: UUID
    created_at: datetime
    updated_at: Optional[datetime] = None

    chunks: List[ChunkEmbeddingRead]

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
        json_encoders={
            datetime: lambda v: v.isoformat(),
            UUID: str,
        },
        exclude_none=True,
    )


class VideoEmbeddingUpdate(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    avg_embedding: Optional[List[float]] = None
    chunks: Optional[List[ChunkEmbeddingCreate]] = None

    model_config = ConfigDict(extra="forbid")