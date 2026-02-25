# src/LLM_Clients/cohere_client.py
from src.LLM_Clients.cohere import CohereClient  # لاحظ الحروف الكبيرة

from src.core.config import settings

def get_co_client() -> CohereClient:
    """
    Returns a configured CohereClient instance using the API key from settings.
    """
    if not settings.COHERE_API_KEY:
        raise ValueError("COHERE_API_KEY is not set in settings")
    
    return CohereClient(api_key=settings.COHERE_API_KEY)