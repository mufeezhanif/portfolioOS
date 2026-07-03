import math
import uuid
from collections.abc import Callable
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import Select, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_admin
from app.core.database import get_db
from app.schemas.common import PaginatedResponse


def _apply_search(stmt: Select, model: Any, search: str | None, fields: list[str]) -> Select:
    if not search:
        return stmt
    clauses = [getattr(model, f).ilike(f"%{search}%") for f in fields if hasattr(model, f)]
    return stmt.where(or_(*clauses)) if clauses else stmt


def _apply_sort(stmt: Select, model: Any, sort_by: str | None, sort_dir: str) -> Select:
    if sort_by and hasattr(model, sort_by):
        col = getattr(model, sort_by)
        return stmt.order_by(col.desc() if sort_dir == "desc" else col.asc())
    if hasattr(model, "created_at"):
        return stmt.order_by(model.created_at.desc())
    return stmt


async def paginate(
    db: AsyncSession,
    stmt: Select,
    page: int,
    page_size: int,
) -> tuple[list[Any], int]:
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = (await db.execute(count_stmt)).scalar_one()
    result = await db.execute(stmt.offset((page - 1) * page_size).limit(page_size))
    return list(result.scalars().all()), total


def make_crud_router(
    *,
    prefix: str,
    model: Any,
    create_schema: type[BaseModel],
    update_schema: type[BaseModel],
    out_schema: type[BaseModel],
    search_fields: list[str],
    tag: str,
    extra_list_filter: Callable[[Select], Select] | None = None,
) -> APIRouter:
    router = APIRouter(prefix=prefix, tags=[tag], dependencies=[Depends(require_admin)])

    @router.get("", response_model=PaginatedResponse[out_schema])
    async def list_items(
        page: int = Query(1, ge=1),
        page_size: int = Query(20, ge=1, le=100),
        search: str | None = None,
        sort_by: str | None = None,
        sort_dir: str = Query("asc", pattern="^(asc|desc)$"),
        db: AsyncSession = Depends(get_db),
    ):
        stmt = select(model)
        if extra_list_filter:
            stmt = extra_list_filter(stmt)
        stmt = _apply_search(stmt, model, search, search_fields)
        stmt = _apply_sort(stmt, model, sort_by, sort_dir)
        items, total = await paginate(db, stmt, page, page_size)
        pages = math.ceil(total / page_size) if total else 0
        return PaginatedResponse(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            pages=pages,
        )

    @router.get("/{item_id}", response_model=out_schema)
    async def get_item(item_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
        item = await db.get(model, item_id)
        if not item:
            raise HTTPException(
                404, detail={"error": {"code": "not_found", "message": "Not found"}}
            )
        return item

    @router.post("", response_model=out_schema, status_code=201)
    async def create_item(body: create_schema, db: AsyncSession = Depends(get_db)):
        item = model(**body.model_dump())
        db.add(item)
        await db.flush()
        await db.refresh(item)
        return item

    @router.patch("/{item_id}", response_model=out_schema)
    async def update_item(
        item_id: uuid.UUID, body: update_schema, db: AsyncSession = Depends(get_db)
    ):
        item = await db.get(model, item_id)
        if not item:
            raise HTTPException(
                404, detail={"error": {"code": "not_found", "message": "Not found"}}
            )
        for key, value in body.model_dump(exclude_unset=True).items():
            setattr(item, key, value)
        await db.flush()
        await db.refresh(item)
        return item

    @router.delete("/{item_id}", status_code=204)
    async def delete_item(item_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
        item = await db.get(model, item_id)
        if not item:
            raise HTTPException(
                404, detail={"error": {"code": "not_found", "message": "Not found"}}
            )
        await db.delete(item)
        return None

    return router
