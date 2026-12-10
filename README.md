# AETLN - Adaptive Evolutionary Tamil Lemmatization Network

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-green.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18-blue.svg)](https://reactjs.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A production-grade Tamil lemmatizer with **adaptive rule evolution**, **graph-based transformations**, **reverse generation validation**, **transformation memory**, and **full explainability**.

## ✨ Features

- 🎯 **True Lemmatization** — Not just stemming; learns morphological transformations
- 📚 **Dictionary Verification** — Validates against multiple Tamil dictionaries
- 🧠 **Adaptive Learning** — Rules evolve based on success/failure statistics
- 🔍 **Full Explainability** — Every prediction comes with a detailed transformation path
- 📊 **Confidence Scoring** — Weighted combination of 8+ signals (grammar, corpus, rules, etc.)
- 🔄 **Reverse Validation** — Regenerates original word from lemma to verify correctness
- 💾 **Transformation Memory** — Caches successful paths for faster future predictions
- 📈 **Evolution Graph** — NetworkX-based visualization of word transformations
- 🌐 **REST API** — Async FastAPI with OpenAPI docs
- 🖥️ **Web Interface** — React dashboard with real-time visualization

## 🚀 Quick Start

### Docker (Recommended)

```bash
# Start all services
docker-compose up -d

# Initialize database
docker-compose exec backend alembic upgrade head

# Seed data (grammar, rules, admin user)
docker-compose exec backend python scripts/setup_all.py

# Access the application
# Frontend: http://localhost:3000
# API Docs: http://localhost:8000/docs
# Login: admin / Admin@123!
```

**Full setup takes ~5 minutes** (see [QUICKSTART.md](QUICKSTART.md))

### Local Development

```bash
# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload

# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

## 📖 Documentation

- **[QUICKSTART.md](QUICKSTART.md)** — Get running in 5 minutes
- **[SETUP.md](SETUP.md)** — Detailed setup, deployment, troubleshooting
- **[ARCHITECTURE.md](ARCHITECTURE.md)** — System design, patterns, extensibility

## 🏗️ Architecture

```
React Frontend (TypeScript, Tailwind)
         ↓
FastAPI Backend (Python 3.11+, Async)
    ├── API Layer (Auth, Validation)
    ├── Service Layer (Business Logic)
    ├── Repository Layer (Data Access)
    └── Engine Layer (15+ NLP Engines)
         ↓
PostgreSQL + Redis
```

**Key Technologies:**
- **Backend**: FastAPI, SQLAlchemy 2.0, Pydantic v2, NetworkX, structlog
- **Frontend**: React 18, TypeScript, Tailwind, React Flow, Recharts
- **Storage**: PostgreSQL 16, Redis 7
- **Patterns**: SOLID, Repository, Strategy, Factory, DI

## 🎯 Usage Examples

### Web UI

1. Navigate to http://localhost:3000
2. Go to **Lemmatizer** page
3. Enter: `மரங்கள்`
4. Result: `மரம்` (with 85% confidence and full explanation)

### REST API

```bash
# Get JWT token
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"Admin@123!"}'

# Lemmatize a word
curl -X POST http://localhost:8000/api/v1/lemmatize \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"word":"படித்தான்","explain":true}'
```

### Python SDK (Future)

```python
from aetln import Lemmatizer

lemmatizer = Lemmatizer(api_key="...")
result = lemmatizer.lemmatize("மரங்கள்")
print(f"Lemma: {result.lemma}, Confidence: {result.confidence}")
```

## 🧪 Testing

```bash
# Backend tests (70%+ coverage)
cd backend && pytest --cov=app

# Frontend linting
cd frontend && npm run lint

# Integration tests
docker-compose exec backend pytest tests/test_lemmatization_pipeline.py -v
```

## 📊 Project Status

✅ **Completed:**
- Core lemmatization pipeline (15 engines)
- Full REST API (13 endpoints)
- React dashboard (11 pages)
- Database schema (14 tables)
- Docker deployment
- Test suite (25+ test files)
- Data import scripts
- Admin panel

🚧 **Future Enhancements:**
- Machine learning integration
- Batch processing API
- Python SDK
- Performance benchmarks vs. other lemmatizers
- Mobile app

## 🤝 Contributing

Contributions are welcome! Areas for contribution:

1. **Tamil Linguistic Rules** — Add morphological/sandhi patterns
2. **Test Coverage** — More edge cases and integration tests
3. **Performance** — Optimization and benchmarking
4. **Documentation** — Tamil language documentation
5. **Dictionary Expansion** — Additional Tamil dictionary sources

## 📜 License

MIT License — See [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

Tamil language resources integrated:
- [Thani Thamizh Agarathi](https://github.com/ThaniThamizhAkarathiKalanjiyam/agarathi)
- [Tamil Corpus](https://github.com/neechalkaran/Tamil-corpus)
- [Open Tamil](https://github.com/Ezhil-Language-Foundation/open-tamil)
- [Indic NLP Library](https://github.com/anoopkunchukuttan/indic_nlp_library)

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/aetln/issues)
- **Documentation**: See docs/ folder
- **API Docs**: http://localhost:8000/docs (when running)

---

**Built with ❤️ for the Tamil language community**
