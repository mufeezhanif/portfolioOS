from fastapi import APIRouter, Depends, Request, Response
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_admin
from app.core.config import get_settings
from app.core.database import get_db
from app.core.limiter import limiter
from app.services import auth as auth_service

router = APIRouter(prefix="/api/auth", tags=["auth"])
settings = get_settings()

REFRESH_COOKIE = "refresh_token"


class LoginRequest(BaseModel):
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


def _set_refresh_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=REFRESH_COOKIE,
        value=token,
        httponly=True,
        secure=settings.ENVIRONMENT == "production",
        samesite="strict",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400,
        path="/api/auth",
    )


def _clear_refresh_cookie(response: Response) -> None:
    response.delete_cookie(key=REFRESH_COOKIE, path="/api/auth")


@router.post("/login", response_model=TokenResponse)
@limiter.limit("5/minute")
async def login(
    request: Request,
    body: LoginRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    try:
        access_token, raw_refresh, _ = await auth_service.login(
            db, body.password, settings.ADMIN_PASSWORD_HASH
        )
    except auth_service.AuthError as e:
        from fastapi import HTTPException

        raise HTTPException(
            status_code=e.status_code,
            detail={"error": {"code": e.code, "message": e.message}},
        )

    _set_refresh_cookie(response, raw_refresh)
    return TokenResponse(access_token=access_token)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    raw_refresh = request.cookies.get(REFRESH_COOKIE)
    if not raw_refresh:
        from fastapi import HTTPException

        raise HTTPException(
            status_code=401,
            detail={"error": {"code": "missing_refresh", "message": "No refresh token"}},
        )

    try:
        access_token, new_refresh, _ = await auth_service.refresh_session(db, raw_refresh)
    except auth_service.AuthError as e:
        from fastapi import HTTPException

        if e.code == "token_reuse":
            _clear_refresh_cookie(response)
        raise HTTPException(
            status_code=e.status_code,
            detail={"error": {"code": e.code, "message": e.message}},
        )

    _set_refresh_cookie(response, new_refresh)
    return TokenResponse(access_token=access_token)


@router.post("/logout")
async def logout(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
    _admin: str = Depends(require_admin),
) -> dict:
    raw_refresh = request.cookies.get(REFRESH_COOKIE)
    await auth_service.logout(db, raw_refresh)
    _clear_refresh_cookie(response)
    return {"status": "ok"}


@router.get("/me")
async def me(admin: str = Depends(require_admin)) -> dict:
    return {"sub": admin, "role": "admin"}
