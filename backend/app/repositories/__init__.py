from app.repositories.word_repository import WordRepository
from app.repositories.dictionary_repository import DictionaryRepository
from app.repositories.rule_repository import RuleRepository
from app.repositories.lemma_history_repository import LemmaHistoryRepository
from app.repositories.corpus_repository import CorpusRepository
from app.repositories.transformation_memory_repository import TransformationMemoryRepository
from app.repositories.user_repository import UserRepository
from app.repositories.grammar_repository import GrammarRepository
from app.repositories.sandhi_repository import SandhiRepository

__all__ = [
    "WordRepository", "DictionaryRepository", "RuleRepository",
    "LemmaHistoryRepository", "CorpusRepository",
    "TransformationMemoryRepository", "UserRepository",
    "GrammarRepository", "SandhiRepository",
]
