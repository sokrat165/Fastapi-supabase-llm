from __future__ import annotations
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from pydantic import BaseModel


class EmbeddingInput(BaseModel):
    """Unified input shape (text or multimodal in future)."""
    texts: List[str]
    # Future: images: Optional[List[str]] = None  # base64 or urls for multimodal


class EmbeddingResponse(BaseModel):
    """Unified embeddings output."""
    embeddings: List[List[float]]          # list of vectors
    model: str
    usage: Optional[Dict[str, int]] = None  # tokens used, if provider returns it
    raw_response: Any = None


class EmbeddingClient(ABC):
    """Abstract base for embedding providers."""

    @abstractmethod
    async def embed(
        self,
        input: EmbeddingInput,
        model: str,
        input_type: str = "search_document",  # cohere-specific: search_document / search_query / classification
        **kwargs: Any,
    ) -> EmbeddingResponse:
        pass