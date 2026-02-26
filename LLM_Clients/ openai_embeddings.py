from openai import OpenAI
from .base import EmbeddingClient  # ← abstract base class

class OpenAIEmbeddingClient(EmbeddingClient):
    def __init__(self, api_key: str):
        self.client = OpenAI(api_key=api_key)

    async def embed_text(self, text: str) -> list[float]:
        response = await self.client.embeddings.create(
            model="text-embedding-3-large",
            input=text
        )
        return response.data[0].embedding