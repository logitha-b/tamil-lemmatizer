from fastapi import APIRouter, Depends, Query
from app.repositories.lemma_history_repository import LemmaHistoryRepository
from app.dependencies import get_history_repo

router = APIRouter(prefix="/history", tags=["History"])

@router.get("")
async def get_history(
    word: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=500),
    repo: LemmaHistoryRepository = Depends(get_history_repo),
) -> list[dict]:
    records = await repo.get_by_word(word, limit=limit) if word else await repo.get_recent(limit=limit)
    return [
        {
            "id": str(r.id),
            "original_word": r.original_word,
            "predicted_lemma": r.predicted_lemma,
            "confidence_score": r.confidence_score,
            "timestamp": r.timestamp.isoformat(),
        }
        for r in records
    ]
