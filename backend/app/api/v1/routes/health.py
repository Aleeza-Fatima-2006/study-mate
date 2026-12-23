from fastapi import APIRouter
from sqlalchemy import text

from app.db.session import DbSession

router = APIRouter()


@router.get("", summary="Liveness probe")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/db", summary="Database + pgvector readiness probe")
async def health_db(session: DbSession) -> dict[str, str]:
    result = await session.execute(
        text("SELECT extversion FROM pg_extension WHERE extname='vector'")
    )
    version = result.scalar_one_or_none()
    return {"status": "ok", "pgvector": version or "missing"}
