# # src/LLM_Client/cohere_embed



# from typing import Any
# import asyncio
# from litellm import embedding as litellm_embedding

# from .embedding_base import EmbeddingClient, EmbeddingInput, EmbeddingResponse
# from src.core.config import settings

# class CohereEmbedClient(EmbeddingClient):
#     def __init__(self, api_key: str | None = None):
#         self.api_key = api_key or settings.COHERE_API_KEY
#         if not self.api_key:
#             raise ValueError("COHERE_API_KEY is required for embeddings")

#     async def embed(
#         self,
#         input: EmbeddingInput,
#         model: str = "embed-multilingual-v3.0",
#         input_type: str = "search_document",
#         **kwargs: Any,
#     ) -> EmbeddingResponse:
#         # Run synchronous embedding in a separate thread
#         response = await asyncio.to_thread(
#             lambda: litellm_embedding(
#                 model=f"cohere/{model}",
#                 input=input.texts,
#                 input_type=input_type,
#                 api_key=self.api_key,
#                 **kwargs,
#             )
#         )

#         embeddings = [item.embedding for item in response.data]

#         usage = None
#         if hasattr(response, "usage") and response.usage:
#             usage = {
#                 "total_tokens": response.usage.total_tokens,
#             }

#         return EmbeddingResponse(
#             embeddings=embeddings,
#             model=model,
#             usage=usage,
#             raw_response=response,
#         )

# src/LLM_Client_cohere_embeded
from typing import Any, List
import asyncio
from litellm import embedding as litellm_embedding

from .embedding_base import EmbeddingClient, EmbeddingInput, EmbeddingResponse
from src.core.config import settings

class CohereEmbedClient(EmbeddingClient):
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or settings.COHERE_API_KEY
        if not self.api_key:
            raise ValueError("COHERE_API_KEY is required for embeddings")

    async def embed(
        self,
        input: EmbeddingInput,
        model: str = "embed-multilingual-v3.0",
        input_type: str = "search_document",
        **kwargs: Any,
    ) -> EmbeddingResponse:
        # Run synchronous embedding in a separate thread
        response = await asyncio.to_thread(
            lambda: litellm_embedding(
                model=f"cohere/{model}",
                input=input.texts,
                input_type=input_type,
                api_key=self.api_key,
                **kwargs,
            )
        )

        # ✅ Access embeddings from dict
        embeddings: List[List[float]] = [item["embedding"] for item in response["data"]]

        usage = None
        if "usage" in response and response["usage"]:
            usage = {
                "total_tokens": response["usage"].get("total_tokens"),
            }

        return EmbeddingResponse(
            embeddings=embeddings,
            model=model,
            usage=usage,
            raw_response=response,
        )