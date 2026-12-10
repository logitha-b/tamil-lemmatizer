from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.models.grammar import GrammarPattern

router = APIRouter(prefix="/grammar", tags=["Grammar"])

@router.get("")
async def list_grammar_patterns(
    pos: str | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
) -> list[dict]:
    stmt = select(GrammarPattern).limit(limit)
    if pos:
        stmt = stmt.where(GrammarPattern.part_of_speech == pos)
    result = await db.execute(stmt)
    return [
        {"id": str(p.id), "pattern_name": p.pattern_name, "part_of_speech": p.part_of_speech,
         "tense": p.tense, "person": p.person, "gender": p.gender, "number": p.number,
         "case": p.case, "suffix_pattern": p.suffix_pattern, "confidence": p.confidence}
        for p in result.scalars().all()
    ]
