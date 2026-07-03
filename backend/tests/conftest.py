import os
from collections.abc import AsyncGenerator

from passlib.context import CryptContext

# Environment must be fully configured before any app imports (settings are cached on first read)
_pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")
TEST_PASSWORD = "test-admin-password"
TEST_HASH = _pwd.hash(TEST_PASSWORD)

os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///:memory:"
os.environ["JWT_SECRET"] = "test-jwt-secret-key-for-pytest-only"
os.environ["ADMIN_PASSWORD_HASH"] = TEST_HASH
os.environ["CORS_ORIGINS"] = "http://localhost:5173"

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.database import Base, get_db
from app.main import app
from app.models.chunk import Chunk

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

# Chunk uses pgvector — excluded from SQLite test schema
_SQLITE_TABLES = [t for t in Base.metadata.sorted_tables if t.name != Chunk.__tablename__]


@pytest.fixture(autouse=True)
def reset_rate_limiter():
    if hasattr(app.state, "limiter") and hasattr(app.state.limiter, "_storage"):
        app.state.limiter._storage.storage.clear()
    yield
    if hasattr(app.state, "limiter") and hasattr(app.state.limiter, "_storage"):
        app.state.limiter._storage.storage.clear()


@pytest_asyncio.fixture
async def db_engine():
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)

    def create_sqlite_tables(sync_conn):
        Base.metadata.create_all(sync_conn, tables=_SQLITE_TABLES)

    async with engine.begin() as conn:
        await conn.run_sync(create_sqlite_tables)
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture
async def db_session(db_engine) -> AsyncGenerator[AsyncSession, None]:
    session_factory = async_sessionmaker(db_engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        yield session


@pytest_asyncio.fixture
async def client(db_engine) -> AsyncGenerator[AsyncClient, None]:
    session_factory = async_sessionmaker(db_engine, class_=AsyncSession, expire_on_commit=False)

    async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
        async with session_factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()
