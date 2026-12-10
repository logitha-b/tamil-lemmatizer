import uuid
from fastapi import APIRouter, Depends, status
from app.schemas.feedback import FeedbackRequest, FeedbackResponse
from app.models.user_correction import UserCorrection
from app.core.database import get_db
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/feedback", tags=["Feedback"])

@router.post("", response_model=FeedbackResponse, status_code=status.HTTP_201_CREATED)
async def submit_feedback(request: FeedbackRequest, db: AsyncSession = Depends(get_db)) -> FeedbackResponse:
    correction = UserCorrection(
        original_word=request.original_word,
        predicted_lemma=request.predicted_lemma,
        correct_lemma=request.correct_lemma,
        confidence=request.confidence,
        notes=request.notes,
    )
    db.add(correction)
    await db.flush()
    await db.refresh(correction)
    return FeedbackResponse(
        id=correction.id,
        original_word=correction.original_word,
        predicted_lemma=correction.predicted_lemma,
        correct_lemma=correction.correct_lemma,
    )
