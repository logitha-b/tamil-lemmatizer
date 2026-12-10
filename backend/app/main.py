"""AETLN FastAPI application entry point."""
from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator
import structlog
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.core.logging import configure_logging, get_logger
from app.core.database import engine
from app.core.redis_client import close_redis
from app.api.v1 import router as api_v1_router

settings = get_settings()
configure_logging(debug=settings.debug)
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    logger.info("aetln_startup", version=settings.app_version, env=settings.environment)
    
    # Load DB-backed rules into engines at startup
    from app.core.database import AsyncSessionFactory
    from app.engines.grammar_validator import GrammarValidator
    from app.engines.sandhi_engine import SandhiEngine
    from app.services.startup_service import load_db_rules
    
    async with AsyncSessionFactory() as session:
        await load_db_rules(session, GrammarValidator(), SandhiEngine())
    
    yield
    await engine.dispose()
    await close_redis()
    logger.info("aetln_shutdown")


app = FastAPI(
    title="AETLN - Adaptive Evolutionary Tamil Lemmatization Network",
    description=(
        "A production-grade Tamil lemmatizer with adaptive rule evolution, "
        "graph-based transformations, reverse generation validation, "
        "transformation memory and full explainability."
    ),
    version=settings.app_version,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include versioned API router
app.include_router(api_v1_router)


@app.get("/health", tags=["Health"])
async def health_check() -> dict:
    return {"status": "healthy", "version": settings.app_version}


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError) -> JSONResponse:
    logger.warning("value_error", path=request.url.path, error=str(exc))
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": str(exc)},
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.error("unhandled_exception", path=request.url.path, error=str(exc))
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"},
    )
