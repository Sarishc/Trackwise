# Trackwise - Quick Start Guide

Get Trackwise up and running in less than 5 minutes!

## Prerequisites

Ensure you have installed:
- **Node.js 18+** (check with `node --version`)
- **Python 3.11+** (check with `python3 --version`)
- **Docker & Docker Compose** (check with `docker --version`)

## One-Command Setup

```bash
make setup
```

This will:
1. ✅ Install all Node.js dependencies
2. ✅ Create Python virtual environment
3. ✅ Install Python dependencies
4. ✅ Create environment files
5. ✅ Start Docker services (Postgres, Redis, MinIO)
6. ✅ Run database migrations

## Start Development

After setup, start the development servers:

```bash
make dev
```

Or start them separately:

```bash
# Terminal 1 - API
cd apps/api
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
make dev

# Terminal 2 - Web
cd apps/web
npm run dev
```

## Access Your Apps

- 🌐 **Web App**: http://localhost:3000
- 🔌 **API**: http://localhost:8000
- 📚 **API Documentation**: http://localhost:8000/docs
- 🗄️ **MinIO Console**: http://localhost:9001 (admin/miniopass123)

## Manual Setup (if make is not available)

### 1. Install Dependencies

```bash
# Root dependencies
npm install

# Web app
cd apps/web
npm install
cd ../..

# API
cd apps/api
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
deactivate
cd ../..
```

### 2. Create Environment Files

See [ENV_SETUP.md](ENV_SETUP.md) for details.

**apps/web/.env.local:**
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

**apps/api/.env:**
```env
DATABASE_URL=postgresql://trackwise:trackwise123@localhost:5432/trackwise
REDIS_URL=redis://localhost:6379/0
CORS_ORIGINS=http://localhost:3000,http://localhost:3001
```

### 3. Start Infrastructure

```bash
docker-compose -f infra/docker-compose.yml up -d
```

### 4. Run Migrations

```bash
cd apps/api
source .venv/bin/activate
alembic upgrade head
```

### 5. Start Development Servers

```bash
# Start API
cd apps/api
source .venv/bin/activate
uvicorn app.main:app --reload

# In another terminal, start web
cd apps/web
npm run dev
```

## Testing Your Setup

1. Visit http://localhost:3000 - you should see the Trackwise home page
2. Click "Go to Dashboard" - you should see the dashboard with API health status
3. Visit http://localhost:8000/docs - you should see the API documentation
4. Try the `/health` endpoint - it should return `{"status": "ok"}`
5. Try the `/db/health` endpoint - it should show database connection status

## Common Issues

### Port Already in Use

If ports 3000, 8000, 5432, or 6379 are in use:

```bash
# Find process using port
lsof -i :3000

# Kill process
kill -9 <PID>
```

### Docker Services Not Starting

```bash
# Check Docker is running
docker ps

# Restart services
docker-compose -f infra/docker-compose.yml restart

# View logs
docker-compose -f infra/docker-compose.yml logs -f
```

### Database Connection Failed

```bash
# Reset database
make reset
```

## Next Steps

- 📖 Read the full [README.md](README.md)
- 🛠️ Check [CONTRIBUTING.md](CONTRIBUTING.md) for development guidelines
- 🔍 Explore the API at http://localhost:8000/docs
- 🎨 Customize the dashboard at `apps/web/src/app/dashboard/page.tsx`

## Stopping Services

```bash
# Stop development servers: Ctrl+C

# Stop Docker services
make stop

# Or manually
docker-compose -f infra/docker-compose.yml down
```

## Useful Commands

```bash
make help       # Show all available commands
make dev        # Start development servers
make stop       # Stop all services
make reset      # Reset database (WARNING: deletes data)
make clean      # Clean build artifacts
```

---

**Happy coding! 🚀**

