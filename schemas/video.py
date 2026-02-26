from pydantic import BaseModel, Field
from typing import List, Optional
from bson import ObjectId
from schemas.chunk import ChunkEmbeddingCreate, ChunkEmbeddingRead  # forward ref or separate file

class VideoEmbeddingCreate(BaseModel):
    """For creating a new video embedding."""
    url: str
    title: Optional[str] = None
    author: Optional[str] = None
    avg_embedding: Optional[List[float]] = None
    chunks: List[ChunkEmbeddingCreate] = Field(default_factory=list)

class VideoEmbeddingRead(VideoEmbeddingCreate):
    """For reading/returning video embedding."""
    id: str  # str(ObjectId)
    user_id: str  # str(ObjectId)

class VideoEmbeddingUpdate(BaseModel):
    """For partial updates."""
    title: Optional[str] = None
    author: Optional[str] = None
    avg_embedding: Optional[List[float]] = None
    chunks: Optional[List[ChunkEmbeddingCreate]] = None