"""Embedding model factory."""

from functools import lru_cache

from langchain.embeddings import init_embeddings

from src.config import get_settings


@lru_cache
def get_embeddings():
    settings = get_settings()
    return init_embeddings(model=settings.embedding_model, provider=settings.embedding_provider)