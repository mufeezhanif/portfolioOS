"""Medium RSS fetcher — caches articles in site_settings.writing_feed."""

from datetime import UTC, datetime

import feedparser
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import SiteSettings


async def fetch_medium_feed(username: str) -> list[dict]:
    if not username:
        return []
    url = f"https://medium.com/feed/@{username}"
    parsed = feedparser.parse(url)
    articles = []
    for entry in parsed.entries[:10]:
        articles.append(
            {
                "title": entry.get("title", ""),
                "link": entry.get("link", ""),
                "excerpt": entry.get("summary", "")[:300],
                "published_at": entry.get("published", ""),
            }
        )
    return articles


async def refresh_writing_cache(db: AsyncSession, username: str) -> list[dict]:
    articles = await fetch_medium_feed(username)
    row = await db.get(SiteSettings, 1)
    if not row:
        row = SiteSettings(id=1, settings={})
        db.add(row)
    settings = dict(row.settings)
    settings["writing_feed"] = articles
    settings["writing_feed_updated_at"] = datetime.now(UTC).isoformat()
    row.settings = settings
    await db.flush()
    return articles
