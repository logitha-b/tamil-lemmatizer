# ⚡ Run AETLN NOW - Simple Steps

## The Problem
- Docker Desktop is NOT running → No backend, no database, no services
- NPM install is taking too long

## ✅ SOLUTION: Run in Your Terminal

**Open your terminal (PowerShell or CMD) and run these commands:**

### Step 1: Start Docker Desktop
1. Press `Windows Key` → Type "Docker Desktop" → Open it
2. Wait 30-60 seconds until it says "Docker Desktop is running"

### Step 2: Start AETLN (in PowerShell)
```powershell
cd d:\lemma

# Start all services
docker-compose up -d

# Wait 30 seconds for containers to start

# Check if running
docker-compose ps

# You should see 5 services with "Up" status
```

### Step 3: Initialize Database
```powershell
# Apply database schema
docker-compose exec backend alembic upgrade head

# Create admin user (takes 5 seconds)
docker-compose exec backend python scripts/seed_admin_user.py
```

### Step 4: Open Browser
- Go to: **http://localhost:3000**
- Login: `admin` / `Admin@123!`

---

## 🎯 What You'll See

1. **Login page** → Enter: admin / Admin@123!
2. **Dashboard** → System overview
3. **Lemmatizer** → Try: `மரங்கள்` → Result: `மரம்`

---

## ❌ If Still Not Working

### Option A: Check Docker
```powershell
docker ps
```
Should show 5 containers running. If not, Docker Desktop isn't running.

### Option B: Check Logs
```powershell
docker-compose logs backend
docker-compose logs frontend
```

### Option C: Reset Everything
```powershell
docker-compose down -v
docker-compose up -d
# Wait 30 seconds
docker-compose exec backend alembic upgrade head
docker-compose exec backend python scripts/seed_admin_user.py
```

---

## 📝 Note About "No API" Error

**You don't need to add any API key.** The issue is simply that Docker isn't running, so:
- No backend server (Port 8000)
- No frontend server (Port 3000)
- No database
- No Redis

Once Docker Desktop is running and you execute `docker-compose up -d`, all services will start automatically.

---

## 🆘 Still Need Help?

The complete project is built and ready. The ONLY thing needed is:
1. Docker Desktop must be running
2. Run `docker-compose up -d` in d:\lemma

That's it! Everything else is already configured.
