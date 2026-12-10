from fastapi import APIRouter
from app.api.v1 import (
    lemmatize, auth, rules, feedback, training,
    evaluate, history, graph, dictionary, statistics,
    confidence, grammar,
)

router = APIRouter(prefix="/api/v1")
router.include_router(lemmatize.router)
router.include_router(auth.router)
router.include_router(rules.router)
router.include_router(feedback.router)
router.include_router(training.router)
router.include_router(evaluate.router)
router.include_router(history.router)
router.include_router(graph.router)
router.include_router(dictionary.router)
router.include_router(statistics.router)
router.include_router(confidence.router)
router.include_router(grammar.router)
