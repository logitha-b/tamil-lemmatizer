# AETLN Setup Guide

Complete setup and deployment instructions for the Adaptive Evolutionary Tamil Lemmatization Network.

## Prerequisites

- **Docker & Docker Compose** (for containerized deployment)
- **Python 3.11+** (for local development)
- **Node.js 20+** (for frontend development)
- **PostgreSQL 16** (included in Docker setup)
- **Redis 7** (included in Docker setup)

## Quick Start with Docker

### 1. Clone and Configure

```bash
# Clone the repository (if from git)
cd d:\lemma

# Copy environment file
cp backend/.env.example backend/.env

# Edit backend/.env and set:
# - SECRET_KEY (generate a 256-bit random key)
# - DATABASE_URL (default is fine for Docker)
# - REDIS_URL (default is fine for Docker)
```

### 2. Start Services

```bash
# Start all services (PostgreSQL, Redis, Backend, Frontend)
docker-compose up -d

# Check status
docker-compose ps
```

### 3. Run Migrations

```bash
# Apply database schema
docker-compose exec backend alembic upgrade head
```

### 4. Seed Data

```bash
# Clone external repositories and import data
docker-compose exec backend python scripts/setup_all.py

# This will:
# - Clone Tamil dictionaries and corpus
# - Seed grammar patterns
# - Seed sandhi rules
# - Seed transformation rules
# - Create admin user (admin / Admin@123!)
# - Import dictionary entries
# - Import corpus frequency data
# - Build database indexes
```

### 5. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Nginx (reverse proxy)**: http://localhost:80

**Default Credentials:**
- Username: `admin`
- Password: `Admin@123!`

⚠️ **IMPORTANT**: Change the admin password immediately in production!

## Local Development Setup

### Backend

```bash
cd backend

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env with your local PostgreSQL and Redis URLs

# Run migrations
alembic upgrade head

# Seed data
python ../scripts/setup_all.py

# Run development server
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev

# The dev server will start at http://localhost:3000
# and proxy API requests to http://localhost:8000
```

## Testing

### Backend Tests

```bash
cd backend

# Create test database
createdb aetln_test

# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_unicode_normalizer.py -v
```

### Frontend Tests

```bash
cd frontend

# Run linter
npm run lint

# Build for production (validates TypeScript)
npm run build
```

## Database Management

### Create Migration

```bash
cd backend
alembic revision --autogenerate -m "Description of change"
```

### Apply Migration

```bash
alembic upgrade head
```

### Rollback Migration

```bash
alembic downgrade -1
```

### Reset Database (Development Only)

```bash
# Drop and recreate
docker-compose down -v
docker-compose up -d
docker-compose exec backend alembic upgrade head
docker-compose exec backend python scripts/setup_all.py
```

## Production Deployment

### Environment Variables

Set these in production:

```bash
# Backend
DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/aetln
REDIS_URL=redis://host:6379/0
SECRET_KEY=<generate-256-bit-key>
DEBUG=false
ENVIRONMENT=production

# Admin credentials
ADMIN_USERNAME=your_admin
ADMIN_EMAIL=admin@yourdomain.com
ADMIN_PASSWORD=<strong-password>
```

### Docker Production Build

```bash
# Build images
docker-compose build

# Start with production config
docker-compose -f docker-compose.yml up -d

# Run migrations
docker-compose exec backend alembic upgrade head

# Seed data
docker-compose exec backend python scripts/setup_all.py
```

### Security Checklist

- [ ] Change default admin password
- [ ] Set strong SECRET_KEY (256-bit random)
- [ ] Enable HTTPS/TLS
- [ ] Configure CORS for your domain
- [ ] Set up firewall rules
- [ ] Enable PostgreSQL SSL
- [ ] Use Redis AUTH
- [ ] Set up backup strategy
- [ ] Configure logging and monitoring
- [ ] Review and restrict API rate limits

## Data Import

### Manual Dictionary Import

```bash
docker-compose exec backend python scripts/import_dictionary.py
```

### Manual Corpus Import

```bash
docker-compose exec backend python scripts/import_corpus.py
```

### Verify Import

```bash
docker-compose exec backend python scripts/verify_import.py
```

## Monitoring

### View Logs

```bash
# All services
docker-compose logs -f

# Backend only
docker-compose logs -f backend

# Frontend only
docker-compose logs -f frontend
```

### Database Queries

```bash
# Connect to PostgreSQL
docker-compose exec postgres psql -U aetln -d aetln

# Check table counts
SELECT 'dictionary' as table_name, COUNT(*) FROM dictionary
UNION ALL
SELECT 'transformation_rules', COUNT(*) FROM transformation_rules
UNION ALL
SELECT 'lemma_history', COUNT(*) FROM lemma_history;
```

## Troubleshooting

### Backend won't start

- Check logs: `docker-compose logs backend`
- Verify DATABASE_URL is correct
- Ensure migrations are applied: `docker-compose exec backend alembic upgrade head`

### Frontend shows API errors

- Check backend is running: `curl http://localhost:8000/health`
- Verify CORS settings in `backend/app/main.py`
- Check network connectivity between containers

### Import scripts fail

- Ensure sufficient disk space (corpus can be large)
- Check repository accessibility (GitHub)
- Verify PostgreSQL has enough connections

### Tests fail

- Ensure test database exists: `aetln_test`
- Check test dependencies are installed
- Run with verbose output: `pytest -v`

## Additional Resources

- **API Documentation**: http://localhost:8000/docs (OpenAPI/Swagger)
- **Tamil Resources**: Repositories cloned to `data/resources/`
- **Logs**: Backend uses structured JSON logging via structlog

## Development Workflow

1. Create feature branch
2. Make changes
3. Run tests: `pytest` and `npm run lint`
4. Test locally with Docker
5. Commit and push
6. Deploy to staging/production

---

For questions or issues, refer to the specification documents or check the inline code documentation.
