from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.models.confidence_history import ConfidenceHistory

router = APIRouter(prefix="/confidence", tags=["Confidence"])

@router.get("")
async def get_confidence_history(
    entity_type: str | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
) -> list[dict]:
    stmt = select(ConfidenceHistory).order_by(ConfidenceHistory.recorded_at.desc()).limit(limit)
    if entity_type:
        stmt = stmt.where(ConfidenceHistory.entity_type == entity_type)
    result = await db.execute(stmt)
    return [
        {"id": str(r.id), "entity_type": r.entity_type, "entity_id": r.entity_id,
         "confidence_value": r.confidence_value, "recorded_at": r.recorded_at.isoformat()}
        for r in result.scalars().all()
    ]
