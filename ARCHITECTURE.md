# AETLN Architecture Documentation

## System Overview

AETLN is a production-grade Tamil lemmatizer with adaptive rule evolution, graph-based transformations, and full explainability.

### Core Principles

1. **Modular Design**: Every engine is independently replaceable via interfaces
2. **SOLID Patterns**: Repository, Strategy, Factory, Dependency Injection
3. **Async-First**: All I/O operations are asynchronous
4. **Type-Safe**: Full Python type hints, Pydantic v2 validation
5. **Observable**: Structured logging, metrics, full request tracing
6. **Testable**: 70%+ code coverage, unit + integration tests

## Architecture Layers

```
┌─────────────────────────────────────────────────────────────┐
│                      React Frontend                         │
│  (TypeScript, Tailwind, React Flow, Recharts)              │
└─────────────────────────────────────────────────────────────┘
                            │ HTTP/REST
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                     FastAPI Backend                         │
│  ┌───────────────────────────────────────────────────────┐ │
│  │  API Layer (Routers, Auth, Validation)               │ │
│  └───────────────────────────────────────────────────────┘ │
│                            │                                │
│  ┌───────────────────────────────────────────────────────┐ │
│  │  Service Layer (Business Logic)                      │ │
│  │  • LemmatizationService                              │ │
│  │  • TrainingService                                   │ │
│  │  • EvaluationService                                 │ │
│  │  • AuthService                                       │ │
│  └───────────────────────────────────────────────────────┘ │
│                            │                                │
│  ┌───────────────────────────────────────────────────────┐ │
│  │  Repository Layer (Data Access)                      │ │
│  │  • WordRepository                                    │ │
│  │  • DictionaryRepository                              │ │
│  │  • RuleRepository                                    │ │
│  │  • etc.                                              │ │
│  └───────────────────────────────────────────────────────┘ │
│                            │                                │
│  ┌───────────────────────────────────────────────────────┐ │
│  │  NLP Engine Layer (Processing)                       │ │
│  │  • UnicodeNormalizer                                 │ │
│  │  • TokenAnalyzer                                     │ │
│  │  • MorphologicalEngine (Strategy Pattern)           │ │
│  │  • SandhiEngine                                      │ │
│  │  • CandidateGenerator                                │ │
│  │  • ConfidenceEngine                                  │ │
│  │  • CandidateRanker                                   │ │
│  │  • GrammarValidator                                  │ │
│  │  • ContextValidator                                  │ │
│  │  • CorpusValidator                                   │ │
│  │  • ReverseGenerator                                  │ │
│  │  • ExplainabilityEngine                              │ │
│  │  • DictionaryEngine                                  │ │
│  │  • EvolutionGraphBuilder (NetworkX)                 │ │
│  │  • RuleEvolutionEngine                               │ │
│  └───────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                            │
        ┌───────────────────┴───────────────────┐
        ▼                                       ▼
┌──────────────────┐                   ┌──────────────────┐
│   PostgreSQL     │                   │      Redis       │
│   (Persistence)  │                   │     (Cache)      │
└──────────────────┘                   └──────────────────┘
```

## Lemmatization Pipeline

### Full Processing Flow

```
Input Word
    │
    ▼
┌─────────────────────┐
│ Unicode Normalizer  │ → NFC normalization, remove zero-width chars
└─────────────────────┘
    │
    ▼
┌─────────────────────┐
│ Check Memory Cache  │ → If high-confidence path exists, return early
└─────────────────────┘
    │ (cache miss)
    ▼
┌─────────────────────┐
│  Token Analyzer     │ → Extract prefixes, suffixes, POS, root fragments
└─────────────────────┘
    │
    ▼
┌─────────────────────┐
│ Candidate Generator │ → Generate multiple lemma hypotheses
│  • Morphological    │   via morphology, sandhi, identity, roots
│  • Sandhi           │
│  • Identity         │
│  • Root Extraction  │
└─────────────────────┘
    │
    ▼
┌─────────────────────┐
│ Score Each Candidate│ → For each candidate:
│  • Dictionary       │   - Verify against dictionary
│  • Grammar          │   - Validate grammar patterns
│  • Corpus           │   - Check frequency in corpus
│  • Context          │   - Bigram evidence with neighbors
│  • Reverse          │   - Regenerate original from lemma
│  • Memory           │   - Check transformation memory
│  • Rule             │   - Rule confidence scores
└─────────────────────┘
    │
    ▼
┌─────────────────────┐
│  Rank Candidates    │ → Weighted score combination
└─────────────────────┘
    │
    ▼
┌─────────────────────┐
│ Select Best + Path  │ → Top-ranked candidate
└─────────────────────┘
    │
    ▼
┌─────────────────────┐
│  Build Explanation  │ → Human-readable transformation narrative
└─────────────────────┘
    │
    ▼
┌─────────────────────┐
│  Persist History    │ → Save to lemma_history table
└─────────────────────┘
    │
    ▼
┌─────────────────────┐
│ Update Memory Cache │ → Record successful path for future use
└─────────────────────┘
    │
    ▼
Return Response
```

## Database Schema

### Core Tables

**words** — Normalized word storage
- `id`, `word`, `normalized_word`, `language`, `status`, `created_at`, `updated_at`

**dictionary** — Tamil dictionary entries
- `id`, `lemma`, `word`, `part_of_speech`, `meaning`, `source_repository`, `confidence`, `metadata`

**transformation_rules** — Morphological transformation rules
- `id`, `rule_name`, `rule_type`, `pattern`, `replacement`, `success_count`, `failure_count`, `confidence_score`, `active`

**grammar_patterns** — Tamil grammar validation patterns
- `id`, `pattern_name`, `part_of_speech`, `tense`, `person`, `gender`, `number`, `case`, `suffix_pattern`

**sandhi_rules** — Sandhi resolution rules
- `id`, `rule_name`, `sandhi_type`, `input_pattern`, `output_pattern`, `confidence`, `priority`

**lemma_history** — Prediction history
- `id`, `original_word`, `predicted_lemma`, `confidence_score`, `transformation_path`, `explanation`, `timestamp`

**transformation_memory** — Successful path cache
- `id`, `word`, `lemma`, `path_hash`, `ordered_steps`, `execution_count`, `average_confidence`, `last_used`

**evolution_graph_nodes** & **evolution_graph_edges** — Graph representation of transformations

**corpus_frequency** — N-gram frequency statistics
- `id`, `ngram`, `ngram_type`, `frequency`, `normalized_frequency`

**user_corrections** — User feedback for training
- `id`, `original_word`, `predicted_lemma`, `correct_lemma`, `user_id`, `processed`

## Design Patterns

### Repository Pattern

- **Purpose**: Abstract data access, hide ORM details
- **Implementation**: `BaseRepository[ModelT]` with async CRUD operations
- **Benefits**: Testable (mock repos), swappable backends

### Strategy Pattern

- **Purpose**: Pluggable transformation strategies
- **Implementation**: `MorphStrategy` base class with implementations like `SuffixStrippingStrategy`, `TenseNormalizationStrategy`
- **Benefits**: Add new morphology rules without changing engine code

### Factory Pattern

- **Purpose**: Create complex objects with dependencies
- **Implementation**: Dependency injection in FastAPI via `Depends()`
- **Benefits**: Single source of truth for object creation

### Dependency Injection

- **Purpose**: Loose coupling between layers
- **Implementation**: `dependencies.py` with factory functions
- **Benefits**: Easy testing, clear dependencies

## Key Technologies

**Backend:**
- FastAPI 0.111 (async web framework)
- SQLAlchemy 2.0 (async ORM)
- Alembic (migrations)
- PostgreSQL 16 (database)
- Redis 7 (cache)
- Pydantic v2 (validation)
- NetworkX (graph algorithms)
- structlog (structured logging)

**Frontend:**
- React 18 (UI framework)
- TypeScript (type safety)
- Tailwind CSS (styling)
- React Flow (graph visualization)
- Recharts (charts)
- Zustand (state management)
- Axios (HTTP client)

**DevOps:**
- Docker & Docker Compose
- Nginx (reverse proxy)
- pytest (testing)
- ruff (linting)

## Scalability Considerations

### Horizontal Scaling

- **Backend**: Stateless FastAPI workers can be load-balanced
- **Database**: PostgreSQL read replicas for read-heavy queries
- **Cache**: Redis Cluster for distributed caching

### Performance Optimization

- **Indexes**: All frequently queried columns are indexed
- **Connection Pooling**: SQLAlchemy async pool (size=20, overflow=10)
- **Caching**: Redis TTL for lemmatization results
- **Async I/O**: All DB and external I/O is async
- **Batch Processing**: Dictionary and corpus imports use batching

### Monitoring

- **Structured Logs**: JSON logs with request IDs, timings
- **Metrics**: Execution time tracked per engine
- **Health Checks**: `/health` endpoint for uptime monitoring
- **API Docs**: OpenAPI spec for integration testing

## Security

- **Authentication**: JWT with access + refresh tokens
- **Authorization**: Role-based (admin, researcher, user)
- **Password Hashing**: bcrypt via passlib
- **Input Validation**: Pydantic v2 strict validation
- **SQL Injection**: SQLAlchemy ORM prevents direct SQL
- **CORS**: Configured for allowed origins only
- **Rate Limiting**: (TODO: add via middleware)

## Extensibility

### Adding a New Morphological Strategy

1. Create class extending `MorphStrategy` in `morphological_engine.py`
2. Implement `apply(word: str) -> list[MorphResult]`
3. Add to `MorphologicalEngine._strategies` list
4. Write unit tests
5. Done — no other code changes needed

### Adding a New Validation Engine

1. Define interface in `engines/interfaces.py`
2. Implement engine class
3. Add to `LemmatizationService` constructor
4. Call in the scoring loop
5. Update `ConfidenceEngine` weights if needed

### Adding a New API Endpoint

1. Create router in `app/api/v1/myrouter.py`
2. Define request/response schemas in `app/schemas/`
3. Import and include router in `app/api/v1/__init__.py`
4. Add authorization decorators if needed
5. Write API tests

---

This architecture supports the full AETLN specification with production-grade quality, modularity, and extensibility.
