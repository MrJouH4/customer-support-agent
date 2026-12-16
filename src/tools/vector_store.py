"""Local Chroma policy retrieval."""

from functools import lru_cache
from pathlib import Path

from src.config import get_settings


@lru_cache
def _collection():
    """Create or open the persistent policy collection on first use."""
    import chromadb
    from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

    settings = get_settings()
    client = chromadb.PersistentClient(path=settings.chroma_persist_directory)
    embedding = DefaultEmbeddingFunction()
    return client.get_or_create_collection(
        name=settings.policy_collection,
        embedding_function=embedding,
    )

def load_policies() -> int:
    """Read every policy file and save it in Chroma."""
    policy_dir = Path("data/policies")
    files = [p for p in policy_dir.glob("*") if p.is_file()]
    if not files:
        return 0
    _collection().upsert(
        ids=[p.name for p in files],
        documents=[p.read_text(encoding="utf-8") for p in files],
    )
    return len(files)

async def search_policies(query: str, limit: int = 3) -> list[str]:
    """Retrieve the closest policy passages for a customer question."""
    policy_dir = Path("data/policies")
    if not policy_dir.exists() or not any(policy_dir.iterdir()):
        return []
    results = _collection().query(query_texts=[query], n_results=limit)
    documents = results.get("documents") or [[]]
    return documents[0]
