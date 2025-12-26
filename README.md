# Trackwise - LifeOps Autopilot

A comprehensive life management system built with modern web technologies.

## Tech Stack

### Frontend (apps/web)
- **Next.js 14** with App Router
- **TypeScript** for type safety
- **Tailwind CSS** for styling
- **shadcn/ui** for UI components
- **TanStack Query** for data fetching

### Backend (apps/api)
- **FastAPI** for high-performance API
- **Pydantic** for data validation
- **SQLAlchemy/SQLModel** for ORM
- **Alembic** for database migrations
- **PostgreSQL** as primary database

### Infrastructure
- **Docker Compose** for local development
- **PostgreSQL** database
- **Redis** for caching
- **MinIO** for S3-compatible object storage

## Quick Start

### Prerequisites
- Node.js 18+ and npm
- Python 3.11+
- Docker and Docker Compose
- Make (optional, for convenience commands)

### 1. Clone and Install Dependencies

```bash
# Install Node.js dependencies
npm install

# Install Python dependencies for API
cd apps/api
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
cd ../..
```

### 2. Setup Environment Variables

```bash
# Copy example env files
cp apps/web/.env.example apps/web/.env.local
cp apps/api/.env.example apps/api/.env
```

Edit the `.env` files if needed. Default values should work for local development.

### 3. Start Infrastructure Services

```bash
# Start Postgres, Redis, and MinIO
npm run docker:up

# Or using docker-compose directly
docker-compose -f infra/docker-compose.yml up -d

# Check logs
npm run docker:logs
```

### 4. Run Database Migrations

```bash
cd apps/api
source .venv/bin/activate
alembic upgrade head
cd ../..
```

### 5. Start Development Servers

#### Option A: Run everything together
```bash
npm run dev
```

#### Option B: Run services separately

**Terminal 1 - API:**
```bash
cd apps/api
source .venv/bin/activate
make dev
# Or: uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Web:**
```bash
cd apps/web
npm run dev
```

### 6. Access the Applications

- **Web App:** http://localhost:3000
- **API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs
- **MinIO Console:** http://localhost:9001 (admin/miniopass123)

## Project Structure

```
trackwise/
├── apps/
│   ├── web/              # Next.js frontend
│   │   ├── src/
│   │   │   ├── app/      # App router pages
│   │   │   ├── components/
│   │   │   └── lib/
│   │   └── package.json
│   └── api/              # FastAPI backend
│       ├── app/
│       │   ├── main.py   # FastAPI application
│       │   ├── models/
│       │   ├── routes/
│       │   └── db/
│       ├── alembic/
│       ├── requirements.txt
│       └── Makefile
├── packages/
│   └── shared/           # Shared TypeScript types
├── infra/
│   └── docker-compose.yml
├── package.json
└── README.md
```

## Available Commands

### Root Level
- `npm run dev` - Start both API and web in development mode
- `npm run dev:web` - Start only web app
- `npm run dev:api` - Start only API
- `npm run build` - Build web app for production
- `npm run docker:up` - Start infrastructure services
- `npm run docker:down` - Stop infrastructure services
- `npm run docker:logs` - View infrastructure logs

### API Commands (apps/api)
- `make dev` - Start API in development mode
- `make migrate` - Run database migrations
- `make migration MESSAGE="description"` - Create new migration
- `make test` - Run API tests
- `make lint` - Run linters

### Web Commands (apps/web)
- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run start` - Start production server
- `npm run lint` - Run ESLint

## Database Migrations

```bash
cd apps/api
source .venv/bin/activate

# Create a new migration
alembic revision --autogenerate -m "Description of changes"

# Apply migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1

# View migration history
alembic history
```

## Development Tips

1. **Hot Reloading:** Both web and API support hot reloading in development mode
2. **API Documentation:** Visit http://localhost:8000/docs for interactive API documentation
3. **Database Access:** Use any Postgres client to connect to `localhost:5432` (credentials in docker-compose.yml)
4. **Redis CLI:** `docker exec -it trackwise-redis redis-cli`
5. **View Logs:** `docker-compose -f infra/docker-compose.yml logs -f [service-name]`

## Troubleshooting

### Port Already in Use
If you get port conflicts, check and kill processes:
```bash
# Check what's using port 3000, 8000, 5432, 6379
lsof -i :3000
lsof -i :8000

# Kill process by PID
kill -9 <PID>
```

### Database Connection Issues
```bash
# Restart Postgres
docker-compose -f infra/docker-compose.yml restart postgres

# Reset database (WARNING: deletes all data)
docker-compose -f infra/docker-compose.yml down -v
docker-compose -f infra/docker-compose.yml up -d
```

### Python Virtual Environment Issues
```bash
cd apps/api
rm -rf .venv
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Contributing

1. Create a feature branch
2. Make your changes
3. Test thoroughly
4. Submit a pull request

## License

MIT

