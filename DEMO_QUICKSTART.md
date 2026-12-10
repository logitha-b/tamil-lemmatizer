# AETLN Demo Quickstart (No Docker Required)

## Current Issue
Docker Desktop is not running, so we can't use the containerized setup.

## Options

### Option 1: Start Docker Desktop First (Recommended)
1. Open **Docker Desktop** from your Start menu
2. Wait for it to fully start (system tray icon shows "Docker Desktop is running")
3. Then run:
   ```powershell
   cd d:\lemma
   docker-compose up -d
   docker-compose ps  # Verify all services are "Up"
   ```
4. Continue with the setup from QUICKSTART.md

### Option 2: Local Development (Requires PostgreSQL + Redis)
You need to install:
- PostgreSQL 16 (https://www.postgresql.org/download/windows/)
- Redis for Windows (https://github.com/microsoftarchive/redis/releases)

Then follow the local development setup in SETUP.md

### Option 3: Demo Mode (Frontend Only - No Backend)
Run just the frontend to explore the UI:

```powershell
cd d:\lemma\frontend
npm install
npm run dev
```

This will start the frontend at http://localhost:3000, but API calls will fail since there's no backend.

## Why Port 3000 is Not Responding

The frontend is not running because:
- Docker containers are not started (Docker Desktop not running)
- Local development server has not been started

## Recommendation

**Start Docker Desktop** - This is the easiest option:
1. Click Start → Search "Docker Desktop"
2. Launch Docker Desktop
3. Wait 30-60 seconds for it to initialize
4. Look for the Docker whale icon in system tray
5. When it says "Docker Desktop is running", proceed with commands above

Once Docker is running, the services will automatically start and you can access:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000/docs
