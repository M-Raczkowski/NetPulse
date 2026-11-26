from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from backend.db.session import get_db
from backend.schemas.incident import IncidentResponse
from backend.services.incident_store import list_incidents

router = APIRouter(prefix="/incidents", tags=["incidents"])


@router.get("", response_model=list[IncidentResponse])
async def get_incidents(
        target: str | None = None,
        is_open: bool | None = None,
        limit: int = 100,
        db: AsyncSession = Depends(get_db)):
    return await list_incidents(db, target, is_open, limit)
