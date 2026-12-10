"""Startup service — loads DB-backed rules into engines at app startup."""
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.grammar_repository import GrammarRepository
from app.repositories.sandhi_repository import SandhiRepository
from app.engines.grammar_validator import GrammarValidator
from app.engines.sandhi_engine import SandhiEngine
from app.core.logging import get_logger

logger = get_logger(__name__)


async def load_db_rules(
    session: AsyncSession,
    grammar_validator: GrammarValidator,
    sandhi_engine: SandhiEngine,
) -> None:
    """
    Load grammar patterns and sandhi rules from the database
    into their respective engines at startup.
    """
    grammar_repo = GrammarRepository(session)
    sandhi_repo = SandhiRepository(session)

    try:
        patterns = await grammar_repo.get_all_as_dicts()
        grammar_validator.load_patterns(patterns)
        logger.info("grammar_patterns_loaded", count=len(patterns))
    except Exception as exc:
        logger.warning("grammar_patterns_load_failed", error=str(exc))

    try:
        rules = await sandhi_repo.get_all_as_dicts()
        sandhi_engine.load_rules(rules)
        logger.info("sandhi_rules_loaded", count=len(rules))
    except Exception as exc:
        logger.warning("sandhi_rules_load_failed", error=str(exc))
