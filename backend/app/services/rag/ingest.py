import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import BlogPost, CaseStudy, Chunk, Faq, Project
from app.models.enums import ChunkSourceType, ContentStatus
from app.services.ai import get_llm_router
from app.services.rag.chunker import chunk_markdown


async def ingest_document(
    db: AsyncSession,
    *,
    source_type: ChunkSourceType,
    source_id: uuid.UUID,
    markdown: str,
    project_id: uuid.UUID | None = None,
    heading_prefix: str = "",
) -> int:
    new_chunks = chunk_markdown(
        markdown,
        source_type=source_type.value,
        source_id=str(source_id),
        project_id=str(project_id) if project_id else None,
        heading_prefix=heading_prefix,
    )
    existing = (
        await db.execute(
            select(Chunk).where(
                Chunk.source_type == source_type.value,
                Chunk.source_id == source_id,
            )
        )
    ).scalars().all()
    existing_hashes = {c.metadata_.get("content_hash") if c.metadata_ else None for c in existing}

    router = get_llm_router()
    ingested = 0
    new_hashes = set()
    for ch in new_chunks:
        new_hashes.add(ch["content_hash"])
        if ch["content_hash"] in existing_hashes:
            continue
        embedding = (await router.embed([ch["content"]]))[0]
        db.add(
            Chunk(
                content=ch["content"],
                embedding=embedding,
                source_type=source_type,
                source_id=source_id,
                project_id=project_id,
                heading=ch.get("heading"),
                token_count=ch.get("token_count"),
                metadata_={"content_hash": ch["content_hash"]},
            )
        )
        ingested += 1

    for c in existing:
        h = c.metadata_.get("content_hash") if c.metadata_ else None
        if h and h not in new_hashes:
            await db.delete(c)  # noqa: SIM105
    await db.flush()
    return ingested


async def reindex_all(db: AsyncSession) -> dict:
    counts = {"case_studies": 0, "blog_posts": 0, "faqs": 0, "projects": 0}
    studies = (
        await db.execute(select(CaseStudy).where(CaseStudy.status == ContentStatus.PUBLISHED))
    ).scalars().all()
    for cs in studies:
        if cs.markdown:
            counts["case_studies"] += await ingest_document(
                db,
                source_type=ChunkSourceType.CASE_STUDY,
                source_id=cs.id,
                markdown=cs.markdown,
                project_id=cs.project_id,
            )
    posts = (
        await db.execute(select(BlogPost).where(BlogPost.status == ContentStatus.PUBLISHED))
    ).scalars().all()
    for post in posts:
        if post.markdown:
            counts["blog_posts"] += await ingest_document(
                db,
                source_type=ChunkSourceType.BLOG,
                source_id=post.id,
                markdown=post.markdown,
            )
    faqs = (await db.execute(select(Faq))).scalars().all()
    for faq in faqs:
        counts["faqs"] += await ingest_document(
            db,
            source_type=ChunkSourceType.FAQ,
            source_id=faq.id,
            markdown=f"{faq.question}\n\n{faq.answer_md}",
        )
    projects = (await db.execute(select(Project))).scalars().all()
    for proj in projects:
        if proj.description_md:
            counts["projects"] += await ingest_document(
                db,
                source_type=ChunkSourceType.PROJECT,
                source_id=proj.id,
                markdown=proj.description_md or "",
                project_id=proj.id,
                heading_prefix=proj.name,
            )
    return counts
