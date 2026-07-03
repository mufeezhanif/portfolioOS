import logging
import math
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import GapQuestion
from app.models.ops import ContentGapCluster

logger = logging.getLogger(__name__)


def _cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b, strict=False))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


async def run_gap_miner(db: AsyncSession) -> int:
    """Cluster low-confidence questions from the last 30 days."""
    since = datetime.now(UTC) - timedelta(days=30)
    questions = (
        await db.execute(select(GapQuestion).where(GapQuestion.created_at >= since))
    ).scalars().all()
    if not questions:
        return 0

    from app.services.ai import get_llm_router

    router = get_llm_router()
    texts = [q.question for q in questions]
    try:
        embeddings = await router.embed(texts)
    except Exception:
        logger.exception("Gap miner embedding failed")
        return 0

    clusters: list[dict] = []
    assigned: set[int] = set()
    threshold = 0.82

    for i, emb in enumerate(embeddings):
        if i in assigned:
            continue
        group = [i]
        assigned.add(i)
        for j, other in enumerate(embeddings):
            if j in assigned:
                continue
            if _cosine(emb, other) >= threshold:
                group.append(j)
                assigned.add(j)
        clusters.append(
            {
                "indices": group,
                "representative": texts[group[0]],
                "questions": [texts[k] for k in group],
            }
        )

    created = 0
    for cluster in clusters:
        existing = (
            await db.execute(
                select(ContentGapCluster).where(
                    ContentGapCluster.representative_question == cluster["representative"],
                    ContentGapCluster.status != "resolved",
                )
            )
        ).scalar_one_or_none()
        if existing:
            existing.questions = cluster["questions"]
            existing.occurrence_count = len(cluster["questions"])
        else:
            db.add(
                ContentGapCluster(
                    representative_question=cluster["representative"],
                    questions=cluster["questions"],
                    occurrence_count=len(cluster["questions"]),
                    status="open",
                )
            )
            created += 1
    return created
