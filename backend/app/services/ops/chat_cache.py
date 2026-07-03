import hashlib
import re

import httpx
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import ChatAnswerCache


def normalize_question(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def question_hash(text: str) -> str:
    return hashlib.sha256(normalize_question(text).encode()).hexdigest()


async def get_cached_answer(db: AsyncSession, question: str) -> str | None:
    h = question_hash(question)
    row = await db.get(ChatAnswerCache, h)
    return row.answer if row else None


async def cache_answer(db: AsyncSession, question: str, answer: str) -> None:
    h = question_hash(question)
    existing = await db.get(ChatAnswerCache, h)
    if existing:
        existing.answer = answer
    else:
        db.add(ChatAnswerCache(question_hash=h, answer=answer))


async def enrich_email_domain(email: str) -> dict:
    domain = email.split("@")[-1].lower()
    free_domains = {"gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "icloud.com"}
    if domain in free_domains:
        return {"domain": domain, "company": None, "site_title": None, "favicon": None}

    site_url = f"https://{domain}"
    meta: dict = {"domain": domain, "company": domain.split(".")[0].title(), "site_url": site_url}
    try:
        async with httpx.AsyncClient(timeout=8, follow_redirects=True) as client:
            r = await client.get(site_url)
            if r.status_code < 400:
                title_match = re.search(r"<title[^>]*>([^<]+)</title>", r.text, re.I)
                if title_match:
                    meta["site_title"] = title_match.group(1).strip()[:200]
                meta["favicon"] = f"https://www.google.com/s2/favicons?domain={domain}&sz=64"
    except Exception:
        pass
    return meta
