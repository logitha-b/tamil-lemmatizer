# AETLN Quick Start (5 Minutes)

Get AETLN running locally in 5 minutes using Docker.

## Step 1: Start Services (1 min)

```bash
cd d:\lemma
docker-compose up -d
```

Wait for all containers to start. Check status:

```bash
docker-compose ps
```

All services should show "Up" status.

## Step 2: Initialize Database (1 min)

```bash
# Apply database schema
docker-compose exec backend alembic upgrade head
```

## Step 3: Seed Data (3 min)

```bash
# Seed grammar patterns, rules, and create admin user
docker-compose exec backend python scripts/seed_grammar_patterns.py
docker-compose exec backend python scripts/seed_sandhi_rules.py
docker-compose exec backend python scripts/seed_transformation_rules.py
docker-compose exec backend python scripts/seed_admin_user.py
```

**Optional** (adds ~5-10 minutes): Import full dictionary and corpus:

```bash
docker-compose exec backend python scripts/clone_resources.py
docker-compose exec backend python scripts/import_dictionary.py
docker-compose exec backend python scripts/import_corpus.py
```

## Step 4: Access Application

Open your browser:

- **Frontend**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs

**Login Credentials:**
- Username: `admin`
- Password: `Admin@123!`

## Quick Test

### Via Web UI
1. Go to http://localhost:3000
2. Login with admin credentials
3. Navigate to **Lemmatizer**
4. Enter a Tamil word: `மரங்கள்`
5. Click **Lemmatize**
6. View the lemma result: `மரம்` with confidence score

### Via API (curl)

```bash
# Health check
curl http://localhost:8000/health

# Get access token
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"Admin@123!"}'

# Lemmatize a word (replace <TOKEN> with access_token from above)
curl -X POST http://localhost:8000/api/v1/lemmatize \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <TOKEN>" \
  -d '{"word":"மரங்கள்","explain":true}'
```

### Via API Docs (Swagger)

1. Open http://localhost:8000/docs
2. Click **Authorize** (top right)
3. Use endpoint `/api/v1/auth/login` to get token
4. Copy `access_token` and paste in Authorization dialog
5. Try `/api/v1/lemmatize` endpoint

## What's Running?

| Service | Port | Description |
|---------|------|-------------|
| Frontend | 3000 | React web application |
| Backend | 8000 | FastAPI REST API |
| Nginx | 80 | Reverse proxy |
| PostgreSQL | 5432 | Database |
| Redis | 6379 | Cache |

## Next Steps

- **Read SETUP.md** for detailed configuration
- **Import full dictionary**: Adds 100K+ entries
- **Import corpus**: Adds frequency statistics
- **Explore API docs**: http://localhost:8000/docs
- **Run tests**: `docker-compose exec backend pytest`

## Stop Services

```bash
docker-compose down
```

To remove all data (reset):

```bash
docker-compose down -v
```

## Troubleshooting

**Services won't start:**
```bash
docker-compose logs
```

**Port already in use:**
Edit `docker-compose.yml` and change port mappings.

**Out of disk space:**
```bash
docker system prune -a
```

**Backend health check fails:**
```bash
docker-compose logs backend
docker-compose exec backend alembic upgrade head
```

---

**Need help?** Check SETUP.md for detailed instructions.
