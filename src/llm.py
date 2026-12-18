"""Chat model factory."""

from functools import lru_cache

from langchain.chat_models import init_chat_model

from src.config import get_settings


@lru_cache
def get_llm():
    settings = get_settings()
    return init_chat_model(settings.model_name, model_provider=settings.model_provider, api_key=settings.gemini_api_key)