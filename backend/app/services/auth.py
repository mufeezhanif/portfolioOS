import hashlib
import uuid
from datetime import UTC, datetime

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import (
    create_access_token,
    generate_refresh_token_value,
    refresh_token_expires_at,
    verify_password,
)
from app.models.refresh_token import RefreshToken


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


class AuthError(Exception):
    def __init__(self, code: str, message: str, status_code: int = 401):
        self.code = code
        self.message = message
        self.status_code = status_code


async def login(
    db: AsyncSession, password: str, admin_password_hash: str
) -> tuple[str, str, uuid.UUID]:
    if not verify_password(password, admin_password_hash):
        raise AuthError("invalid_credentials", "Invalid password")

    family_id = uuid.uuid4()
    raw_refresh = generate_refresh_token_value()
    token_hash = _hash_token(raw_refresh)

    db.add(
        RefreshToken(
            token_hash=token_hash,
            family_id=family_id,
            expires_at=refresh_token_expires_at(),
        )
    )
    await db.flush()

    access_token = create_access_token()
    return access_token, raw_refresh, family_id


async def refresh_session(
    db: AsyncSession, raw_refresh: str
) -> tuple[str, str, uuid.UUID]:
    token_hash = _hash_token(raw_refresh)

    result = await db.execute(
        select(RefreshToken).where(RefreshToken.token_hash == token_hash)
    )
    stored = result.scalar_one_or_none()

    if stored is None:
        raise AuthError("invalid_refresh_token", "Invalid refresh token")

    if stored.revoked:
        await _revoke_family(db, stored.family_id)
        await db.commit()
        raise AuthError("token_reuse", "Refresh token reuse detected; session revoked")

    if stored.expires_at.replace(tzinfo=UTC) < datetime.now(UTC):
        raise AuthError("token_expired", "Refresh token expired")

    # Rotate: revoke old token, issue new one in same family
    stored.revoked = True
    new_raw = generate_refresh_token_value()
    new_hash = _hash_token(new_raw)

    db.add(
        RefreshToken(
            token_hash=new_hash,
            family_id=stored.family_id,
            expires_at=refresh_token_expires_at(),
        )
    )
    await db.flush()

    access_token = create_access_token()
    return access_token, new_raw, stored.family_id


async def logout(db: AsyncSession, raw_refresh: str | None) -> None:
    if not raw_refresh:
        return

    token_hash = _hash_token(raw_refresh)
    result = await db.execute(
        select(RefreshToken).where(RefreshToken.token_hash == token_hash)
    )
    stored = result.scalar_one_or_none()
    if stored:
        await _revoke_family(db, stored.family_id)
        await db.flush()


async def _revoke_family(db: AsyncSession, family_id: uuid.UUID) -> None:
    await db.execute(
        update(RefreshToken)
        .where(RefreshToken.family_id == family_id)
        .values(revoked=True)
    )
