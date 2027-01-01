import asyncio
from pathlib import Path

from sqlalchemy import text

from src.embedding import get_embeddings
from src.tools.chunking import PolicyChunk, load_all_chunks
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

async def search_chunks(question: str, limit: int = 3, language: str | None = None) -> list[PolicyChunk]:
    question_vector = str(await get_embeddings().aembed_query(question))

    async with _session_factory()() as session:
        result = await session.execute(text(
                    """
                    SELECT source, policy_type, language, section, content 
                    FROM policy_chunks
                    WHERE CAST(:language AS TEXT) IS NULL OR language = :language
                    ORDER BY embedding <=> :question_vector
                    LIMIT :limit
                    """
                    ),
                    {"question_vector": question_vector, "limit": limit, "language": language})

    rows = result.mappings().all()
    return [PolicyChunk(**row) for row in rows]

async def search_keywords(question: str, limit: int = 3, language: str | None = None) -> list[PolicyChunk]:
    
    async with _session_factory()() as session:
        result = await session.execute(text(
                    """
                    WITH query AS (
                        SELECT replace(plainto_tsquery('english', :question)::text, '&', '|')::tsquery
                            || replace(plainto_tsquery('arabic', :question)::text, '&', '|')::tsquery AS words
                    )
                    SELECT source, policy_type, language, section, content
                    FROM policy_chunks, query
                    WHERE search_text @@ words
                        AND (CAST(:language AS TEXT) IS NULL OR language = :language)
                    ORDER BY ts_rank(search_text, words) DESC
                    LIMIT :limit
                    """
                    ),
                    {"question": question, "limit": limit, "language": language})

    rows = result.mappings().all()
    return [PolicyChunk(**row) for row in rows]

def merge_rrf(lists: list[list[PolicyChunk]], limit: int = 3) -> list[PolicyChunk]:
    """Join ranked lists with Reciprocal Rank Fusion: points = 1 / (60 + place)."""
    points = {}
    chunks = {}
    for ranked_list in lists:
        for place, chunk in enumerate(ranked_list, start=1):
            key = (chunk.source, chunk.section)
            chunks[key] = chunk
            points[key] = points.get(key, 0) + 1 / (60 + place)

    best_keys = sorted(points, key=points.get, reverse=True)
    return [chunks[key] for key in best_keys[:limit]]

async def search_hybrid(question: str, limit: int = 3, language: str | None = None) -> list[PolicyChunk]:
    """Search by meaning and by words, then join the two results."""
    vector_chunks = await search_chunks(question, limit=10, language=language)
    keyword_chunks = await search_keywords(question, limit=10, language=language)
    return merge_rrf([vector_chunks, keyword_chunks], limit)

if __name__ == "__main__":
    print(asyncio.run(save_policy_chunks()))