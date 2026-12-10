from fastapi import APIRouter, Depends
from app.schemas.lemma import (
    LemmatizeRequest, LemmatizeResponse,
    SentenceLemmatizeRequest, SentenceLemmatizeResponse,
)
from app.services.lemmatization_service import LemmatizationService
from app.dependencies import get_lemmatization_service

router = APIRouter(prefix="/lemmatize", tags=["Lemmatization"])

@router.post("", response_model=LemmatizeResponse)
async def lemmatize_word(
    request: LemmatizeRequest,
    service: LemmatizationService = Depends(get_lemmatization_service),
) -> LemmatizeResponse:
    return await service.lemmatize(request)

@router.post("/sentence", response_model=SentenceLemmatizeResponse)
async def lemmatize_sentence(
    request: SentenceLemmatizeRequest,
    service: LemmatizationService = Depends(get_lemmatization_service),
) -> SentenceLemmatizeResponse:
    return await service.lemmatize_sentence(request)
