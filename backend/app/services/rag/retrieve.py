import uuid
from dataclasses import dataclass

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Chunk
from app.services.ai import get_llm_router

RRF_K = 60
TOP_K = 6
LOW_CONFIDENCE_THRESHOLD = 0.45


@dataclass
class RetrievedChunk:
    id: uuid.UUID
    content: str
    heading: str | None
    source_type: str
    source_id: uuid.UUID
    cosine_score: float
    fts_score: float
    rrf_score: float


def reciprocal_rank_fusion(
    vector_results: list[tuple[uuid.UUID, float]],
    fts_results: list[tuple[uuid.UUID, float]],
    k: int = RRF_K,
) -> list[tuple[uuid.UUID, float]]:
    scores: dict[uuid.UUID, float] = {}
    for rank, (cid, _) in enumerate(vector_results):
        scores[cid] = scores.get(cid, 0) + 1 / (k + rank + 1)
    for rank, (cid, _) in enumerate(fts_results):
        scores[cid] = scores.get(cid, 0) + 1 / (k + rank + 1)
    return sorted(scores.items(), key=lambda x: x[1], reverse=True)


async def hybrid_retrieve(
    db: AsyncSession,
    query: str,
    *,
    project_id: uuid.UUID | None = None,
    top_k: int = TOP_K,
) -> tuple[list[RetrievedChunk], bool]:
    scope_filter = "AND project_id = :project_id" if project_id else ""
    params: dict = {"query": query, "limit": 20}
    if project_id:
        params["project_id"] = str(project_id)

    fts_sql = text(f"""
        SELECT id, ts_rank(to_tsvector('english', content), plainto_tsquery('english', :query)) AS score
        FROM chunks
        WHERE to_tsvector('english', content) @@ plainto_tsquery('english', :query) {scope_filter}
        ORDER BY score DESC
        LIMIT :limit
    """)

    query_embedding: list[float] | None = None
    try:
        router = get_llm_router()
        query_embedding = (await router.embed([query]))[0]
    except Exception:
        query_embedding = None

    if query_embedding is None:
        try:
            fts_rows = (await db.execute(fts_sql, params)).all()
        except Exception:
            await db.rollback()
            return await _fallback_chunks(db, project_id, top_k)

        results: list[RetrievedChunk] = []
        for cid, fts_score in fts_rows[:top_k]:
            chunk = await db.get(Chunk, cid)
            if not chunk:
                continue
            results.append(
                RetrievedChunk(
                    id=chunk.id,
                    content=chunk.content,
                    heading=chunk.heading,
                    source_type=chunk.source_type.value if hasattr(chunk.source_type, "value") else str(chunk.source_type),
                    source_id=chunk.source_id,
                    cosine_score=0.0,
                    fts_score=float(fts_score),
                    rrf_score=float(fts_score),
                )
            )
        return results, len(results) == 0

    embedding_str = "[" + ",".join(str(v) for v in query_embedding) + "]"
    params["embedding"] = embedding_str

    vector_sql = text(f"""
        SELECT id, 1 - (embedding <=> CAST(:embedding AS vector)) AS score
        FROM chunks
        WHERE embedding IS NOT NULL {scope_filter}
        ORDER BY embedding <=> CAST(:embedding AS vector)
        LIMIT :limit
    """)

    try:
        vec_rows = (await db.execute(vector_sql, params)).all()
        fts_rows = (await db.execute(fts_sql, params)).all()
    except Exception:
        await db.rollback()
        return await _fallback_chunks(db, project_id, top_k)

    vec_map = {row[0]: float(row[1]) for row in vec_rows}
    fts_map = {row[0]: float(row[1]) for row in fts_rows}
    fused = reciprocal_rank_fusion(list(vec_map.items()), list(fts_map.items()))[:top_k]

    results: list[RetrievedChunk] = []
    best_cosine = 0.0
    for cid, rrf_score in fused:
        chunk = await db.get(Chunk, cid)
        if not chunk:
            continue
        cosine = vec_map.get(cid, 0.0)
        best_cosine = max(best_cosine, cosine)
        results.append(
            RetrievedChunk(
                id=chunk.id,
                content=chunk.content,
                heading=chunk.heading,
                source_type=chunk.source_type.value if hasattr(chunk.source_type, "value") else str(chunk.source_type),
                source_id=chunk.source_id,
                cosine_score=cosine,
                fts_score=fts_map.get(cid, 0.0),
                rrf_score=rrf_score,
            )
        )

    low_confidence = best_cosine < LOW_CONFIDENCE_THRESHOLD
    return results, low_confidence


async def _fallback_chunks(
    db: AsyncSession,
    project_id: uuid.UUID | None,
    top_k: int,
) -> tuple[list[RetrievedChunk], bool]:
    stmt = select(Chunk)
    if project_id:
        stmt = stmt.where(Chunk.project_id == project_id)
    chunks = (await db.execute(stmt.limit(top_k))).scalars().all()
    results = [
        RetrievedChunk(
            id=c.id,
            content=c.content,
            heading=c.heading,
            source_type=c.source_type.value if hasattr(c.source_type, "value") else str(c.source_type),
            source_id=c.source_id,
            cosine_score=0.5,
            fts_score=0.0,
            rrf_score=0.5,
        )
        for c in chunks
    ]
    return results, len(results) == 0


def wrap_context(chunks: list[RetrievedChunk]) -> str:
    parts = []
    for i, ch in enumerate(chunks):
        parts.append(f"<context chunk={i + 1} source={ch.source_type}>\n{ch.content}\n</context>")
    return "\n\n".join(parts)
