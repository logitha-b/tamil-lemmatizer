from fastapi import APIRouter, Depends, Query
from app.repositories.dictionary_repository import DictionaryRepository
from app.schemas.dictionary import DictionaryEntryRead, DictionaryVerificationResult
from app.engines.dictionary_engine import DictionaryEngine
from app.dependencies import get_dict_repo, get_dict_engine

router = APIRouter(prefix="/dictionary", tags=["Dictionary"])

@router.get("/verify/{word}", response_model=DictionaryVerificationResult)
async def verify_word(word: str, engine: DictionaryEngine = Depends(get_dict_engine)) -> DictionaryVerificationResult:
    result = await engine.verify(word)
    return DictionaryVerificationResult(
        word=word,
        is_verified=result["is_verified"],
        matched_lemma=result["matched_lemma"],
        match_type=result["match_type"],
        confidence=result["confidence"],
        entries=[DictionaryEntryRead.model_validate(e) for e in result["entries"]],
    )

@router.get("/search", response_model=list[DictionaryEntryRead])
async def search_dictionary(
    q: str = Query(min_length=1),
    limit: int = Query(default=20, ge=1, le=100),
    repo: DictionaryRepository = Depends(get_dict_repo),
) -> list[DictionaryEntryRead]:
    entries = await repo.fuzzy_search(q)
    return [DictionaryEntryRead.model_validate(e) for e in entries[:limit]]
