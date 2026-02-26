from typing import Literal

from src.core.config import get_settings

from .embedding_base import EmbeddingClient
from .cohere_embed import CohereEmbedClient

# Add more when you support others (openai, voyage, etc.)
EmbeddingProvider = Literal["cohere"]  # "openai", "local", etc. later

def get_embedding_client(
    provider: EmbeddingProvider = "cohere"
) -> EmbeddingClient:
    settings = get_settings()

    if provider == "cohere":
        return CohereEmbedClient()

    # Future placeholders
    # elif provider == "openai":
    #     return OpenAIEmbedClient(api_key=settings.OPENAI_API_KEY)
    # elif provider == "groq":   # not supported yet
    #     raise NotImplementedError("Groq does not support embeddings natively (2026)")

    raise ValueError(f"Unsupported embedding provider: {provider}")