from pathlib import Path

from sqlalchemy import text

from src.embedding import get_embeddings
from src.tools.chunking import load_all_chunks
from src.tools.database import _session_factory


async def save_policy_chunks() -> int:
    rows = []
    chunks = load_all_chunks(Path("data/policies"))
    content_chunks = [chunk.content for chunk in chunks]
    vectors = await get_embeddings().aembed_documents(content_chunks)
    for chunk, vector in zip(chunks, vectors):
        row = chunk.model_dump()
        row["embedding"] = str(vector)
        rows.append(row)

    async with _session_factory()() as session:
        await session.execute(text("DELETE FROM policy_chunks"))
        await session.execute(text(
            "INSERT INTO policy_chunks (source, policy_type, language, section, content, embedding) VALUES (:source, :policy_type, :language, :section, :content, :embedding)"
            ), rows)
        await session.commit()

    return len(chunks)