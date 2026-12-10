"""FastAPI dependency injection - wires repositories, engines and services."""
from __future__ import annotations
from functools import lru_cache
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import decode_token
from app.core.logging import get_logger

from app.repositories import (
    WordRepository, DictionaryRepository, RuleRepository,
    LemmaHistoryRepository, CorpusRepository,
    TransformationMemoryRepository, UserRepository,
)
from app.engines import (
    UnicodeNormalizerEngine, TokenAnalyzerEngine, MorphologicalEngine,
    SandhiEngine, CandidateGenerator, ConfidenceEngine, CandidateRanker,
    EvolutionGraphBuilder, GrammarValidator, ContextValidator,
    CorpusValidator, ReverseGenerator, ExplainabilityEngine,
    DictionaryEngine, RuleEvolutionEngine,
)
from app.services import LemmatizationService, AuthService, TrainingService, EvaluationService
from app.schemas.auth import UserRead
from fastapi import HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

logger = get_logger(__name__)
bearer_scheme = HTTPBearer()

# --- Shared singleton graph builder (in-memory, replaced by Redis/DB in prod) ---
_graph_builder = EvolutionGraphBuilder()


def get_graph_builder() -> EvolutionGraphBuilder:
    return _graph_builder


# --- Repository factories ---

def get_word_repo(db: AsyncSession = Depends(get_db)) -> WordRepository:
    return WordRepository(db)


def get_dict_repo(db: AsyncSession = Depends(get_db)) -> DictionaryRepository:
    return DictionaryRepository(db)


def get_rule_repo(db: AsyncSession = Depends(get_db)) -> RuleRepository:
    return RuleRepository(db)


def get_history_repo(db: AsyncSession = Depends(get_db)) -> LemmaHistoryRepository:
    return LemmaHistoryRepository(db)


def get_corpus_repo(db: AsyncSession = Depends(get_db)) -> CorpusRepository:
    return CorpusRepository(db)


def get_memory_repo(db: AsyncSession = Depends(get_db)) -> TransformationMemoryRepository:
    return TransformationMemoryRepository(db)


def get_user_repo(db: AsyncSession = Depends(get_db)) -> UserRepository:
    return UserRepository(db)


# --- Engine factories ---

def get_normalizer() -> UnicodeNormalizerEngine:
    return UnicodeNormalizerEngine()


def get_token_analyzer() -> TokenAnalyzerEngine:
    return TokenAnalyzerEngine()


def get_morph_engine() -> MorphologicalEngine:
    return MorphologicalEngine()


def get_sandhi_engine() -> SandhiEngine:
    return SandhiEngine()


def get_candidate_generator(
    morph: MorphologicalEngine = Depends(get_morph_engine),
    sandhi: SandhiEngine = Depends(get_sandhi_engine),
) -> CandidateGenerator:
    return CandidateGenerator(morph, sandhi)


def get_confidence_engine() -> ConfidenceEngine:
    return ConfidenceEngine()


def get_ranker(
    conf: ConfidenceEngine = Depends(get_confidence_engine),
) -> CandidateRanker:
    return CandidateRanker(conf)


def get_grammar_validator() -> GrammarValidator:
    return GrammarValidator()


def get_context_validator(
    corpus_repo: CorpusRepository = Depends(get_corpus_repo),
) -> ContextValidator:
    return ContextValidator(corpus_repo)


def get_corpus_validator(
    corpus_repo: CorpusRepository = Depends(get_corpus_repo),
) -> CorpusValidator:
    return CorpusValidator(corpus_repo)


def get_reverse_generator() -> ReverseGenerator:
    return ReverseGenerator()


def get_explainer() -> ExplainabilityEngine:
    return ExplainabilityEngine()


def get_dict_engine(
    dict_repo: DictionaryRepository = Depends(get_dict_repo),
) -> DictionaryEngine:
    return DictionaryEngine(dict_repo)


def get_rule_evolution_engine(
    rule_repo: RuleRepository = Depends(get_rule_repo),
) -> RuleEvolutionEngine:
    return RuleEvolutionEngine(rule_repo)


# --- Service factories ---

def get_lemmatization_service(
    normalizer: UnicodeNormalizerEngine = Depends(get_normalizer),
    token_analyzer: TokenAnalyzerEngine = Depends(get_token_analyzer),
    candidate_gen: CandidateGenerator = Depends(get_candidate_generator),
    confidence: ConfidenceEngine = Depends(get_confidence_engine),
    ranker: CandidateRanker = Depends(get_ranker),
    grammar: GrammarValidator = Depends(get_grammar_validator),
    context: ContextValidator = Depends(get_context_validator),
    corpus: CorpusValidator = Depends(get_corpus_validator),
    reverse: ReverseGenerator = Depends(get_reverse_generator),
    explainer: ExplainabilityEngine = Depends(get_explainer),
    dictionary: DictionaryEngine = Depends(get_dict_engine),
    graph: EvolutionGraphBuilder = Depends(get_graph_builder),
    history_repo: LemmaHistoryRepository = Depends(get_history_repo),
    memory_repo: TransformationMemoryRepository = Depends(get_memory_repo),
) -> LemmatizationService:
    return LemmatizationService(
        normalizer=normalizer,
        token_analyzer=token_analyzer,
        candidate_generator=candidate_gen,
        confidence_engine=confidence,
        ranker=ranker,
        grammar_validator=grammar,
        context_validator=context,
        corpus_validator=corpus,
        reverse_generator=reverse,
        explainer=explainer,
        dictionary_engine=dictionary,
        graph_builder=graph,
        history_repo=history_repo,
        memory_repo=memory_repo,
    )


def get_auth_service(
    user_repo: UserRepository = Depends(get_user_repo),
) -> AuthService:
    return AuthService(user_repo)


def get_training_service(
    rule_repo: RuleRepository = Depends(get_rule_repo),
    evolution: RuleEvolutionEngine = Depends(get_rule_evolution_engine),
    db: AsyncSession = Depends(get_db),
) -> TrainingService:
    return TrainingService(rule_repo, evolution, db)


def get_evaluation_service(
    lemmatize_svc: LemmatizationService = Depends(get_lemmatization_service),
) -> EvaluationService:
    return EvaluationService(lemmatize_svc)


# --- Auth dependencies ---

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    user_repo: UserRepository = Depends(get_user_repo),
) -> UserRead:
    try:
        payload = decode_token(credentials.credentials)
        user_id: str = payload["sub"]
    except (ValueError, KeyError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    auth_svc = AuthService(user_repo)
    user = await auth_svc.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user


def require_roles(*roles: str):
    async def checker(current_user: UserRead = Depends(get_current_user)) -> UserRead:
        if current_user.role not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
        return current_user
    return checker
