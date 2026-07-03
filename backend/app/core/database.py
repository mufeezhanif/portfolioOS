from collections.abc import AsyncGenerator
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.core.config import get_settings

# libpq-style query params that asyncpg's connect() does not accept
_LIBPQ_ONLY_PARAMS = {"sslmode", "channel_binding", "options"}


def _normalize_database_url(url: str) -> tuple[str, bool]:
    """Ensure asyncpg driver; strip libpq-only params. Returns (url, wants_ssl)."""
    if url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+asyncpg://", 1)
    elif url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql+asyncpg://", 1)

    if not url.startswith("postgresql+asyncpg://"):
        return url, False

    parts = urlsplit(url)
    params = dict(parse_qsl(parts.query))
    wants_ssl = params.get("sslmode", "") not in ("", "disable") or "neon" in parts.netloc
    kept = {k: v for k, v in params.items() if k not in _LIBPQ_ONLY_PARAMS}
    url = urlunsplit(parts._replace(query=urlencode(kept)))
    return url, wants_ssl


def _create_engine():
    settings = get_settings()
    url, wants_ssl = _normalize_database_url(settings.DATABASE_URL)
    is_postgres = url.startswith("postgresql+asyncpg://")
    return create_async_engine(
        url,
        echo=False,
        connect_args={"ssl": "require"} if (wants_ssl and is_postgres) else {},
    )


engine = _create_engine()

async_session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
