from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.models.lemma_history import LemmaHistory
from app.models.transformation_rule import TransformationRule
from app.models.dictionary import DictionaryEntry

router = APIRouter(prefix="/statistics", tags=["Statistics"])

@router.get("")
async def get_statistics(db: AsyncSession = Depends(get_db)) -> dict:
    total = await db.scalar(select(func.count()).select_from(LemmaHistory))
    rules = await db.scalar(select(func.count()).select_from(TransformationRule).where(TransformationRule.active == True))
    dicts = await db.scalar(select(func.count()).select_from(DictionaryEntry))
    avg = await db.scalar(select(func.avg(LemmaHistory.confidence_score)))
    return {
        "total_lemmatizations": total or 0,
        "active_rules": rules or 0,
        "dictionary_entries": dicts or 0,
        "average_confidence": float(avg or 0.0),
    }
