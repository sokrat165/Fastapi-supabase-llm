# src/schemas/chunk.py
from pydantic import BaseModel, Field
from typing import List


class ChunkEmbeddingBase(BaseModel):
    """Common fields for chunk (used in create/read)."""
    text: str = Field(..., min_length=1, description="Transcript text of this chunk")
    start_time: float = Field(..., ge=0, description="Start timestamp in seconds")
    end_time: float = Field(..., ge=0, description="End timestamp in seconds")
    embedding: List[float] = Field(
        ..., min_items=128, description="Vector embedding (e.g. 1024 dims from Cohere)"
    )


class ChunkEmbeddingCreate(ChunkEmbeddingBase):
    """Input schema when creating/updating chunks."""
    pass  # No extra fields needed for creation


class ChunkEmbeddingRead(ChunkEmbeddingBase):
    """Output schema for chunks (same as create for embedded case)."""
    pass