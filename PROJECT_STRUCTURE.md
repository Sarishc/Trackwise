# Trackwise Project Structure

Complete overview of the Trackwise monorepo structure.

## Directory Layout

```
trackwise/
├── apps/                           # Applications
│   ├── web/                       # Next.js Frontend (Port 3000)
│   │   ├── src/
│   │   │   ├── app/              # App Router
│   │   │   │   ├── page.tsx      # Home page
│   │   │   │   ├── layout.tsx    # Root layout
│   │   │   │   ├── globals.css   # Global styles
│   │   │   │   └── dashboard/    # Dashboard pages
│   │   │   │       ├── page.tsx  # Dashboard main page
│   │   │   │       └── layout.tsx # Dashboard layout (with sidebar)
│   │   │   ├── components/       # React components
│   │   │   │   ├── providers.tsx # TanStack Query provider
│   │   │   │   ├── sidebar.tsx   # Sidebar navigation
│   │   │   │   └── ui/           # shadcn/ui components
│   │   │   │       ├── button.tsx
│   │   │   │       └── card.tsx
│   │   │   └── lib/
│   │   │       └── utils.ts      # Utility functions
│   │   ├── package.json          # Dependencies
│   │   ├── tsconfig.json         # TypeScript config
│   │   ├── tailwind.config.ts    # Tailwind config
│   │   ├── next.config.js        # Next.js config
│   │   ├── postcss.config.js     # PostCSS config
│   │   ├── components.json       # shadcn/ui config
│   │   └── .eslintrc.json        # ESLint config
│   │
│   └── api/                      # FastAPI Backend (Port 8000)
│       ├── app/
│       │   ├── __init__.py
│       │   ├── main.py           # FastAPI app entry point
│       │   ├── core/             # Core functionality
│       │   │   ├── config.py     # Settings & configuration
│       │   │   └── __init__.py
│       │   ├── db/               # Database
│       │   │   ├── session.py    # SQLAlchemy session
│       │   │   └── __init__.py
│       │   └── routes/           # API routes
│       │       ├── health.py     # Health check endpoints
│       │       └── __init__.py
│       ├── alembic/              # Database migrations
│       │   ├── versions/         # Migration files
│       │   ├── env.py            # Alembic environment
│       │   └── script.py.mako    # Migration template
│       ├── alembic.ini           # Alembic config
│       ├── requirements.txt      # Python dependencies
│       └── Makefile              # Common commands
│
├── packages/                      # Shared packages
│   └── shared/                   # Shared TypeScript types
│       ├── src/
│       │   ├── index.ts          # Package entry point
│       │   └── types/            # Type definitions
│       │       ├── api.ts        # API types
│       │       └── entities.ts   # Entity types
│       ├── package.json
│       ├── tsconfig.json
│       └── README.md
│
├── infra/                        # Infrastructure
│   ├── docker-compose.yml        # Docker services configuration
│   └── README.md                 # Infrastructure docs
│
├── scripts/                      # Utility scripts
│   ├── setup.sh                  # Initial setup script
│   ├── start.sh                  # Start services
│   ├── stop.sh                   # Stop services
│   └── reset.sh                  # Reset database
│
├── package.json                  # Root package.json (workspaces)
├── Makefile                      # Root Makefile
├── README.md                     # Main documentation
├── QUICKSTART.md                 # Quick start guide
├── ENV_SETUP.md                  # Environment setup guide
├── CONTRIBUTING.md               # Contributing guidelines
├── LICENSE                       # MIT License
├── .gitignore                    # Git ignore rules
├── .prettierrc                   # Prettier config
└── .editorconfig                 # Editor config
```

## Technology Stack

### Frontend (apps/web)
- **Framework**: Next.js 14 with App Router
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **UI Components**: shadcn/ui (Radix UI)
- **Icons**: Lucide React
- **Data Fetching**: TanStack Query (React Query)
- **State Management**: React hooks + TanStack Query

### Backend (apps/api)
- **Framework**: FastAPI
- **Language**: Python 3.11+
- **Validation**: Pydantic
- **ORM**: SQLAlchemy + SQLModel
- **Migrations**: Alembic
- **Database**: PostgreSQL
- **Cache**: Redis
- **Storage**: MinIO (S3-compatible)

### Infrastructure
- **Container**: Docker & Docker Compose
- **Database**: PostgreSQL 15
- **Cache**: Redis 7
- **Object Storage**: MinIO

## Key Features

### Frontend
✅ Modern Next.js App Router setup
✅ Tailwind CSS configured with design system
✅ shadcn/ui components (Button, Card)
✅ TanStack Query for data fetching
✅ Sidebar navigation layout
✅ Dashboard page with API health check
✅ TypeScript throughout
✅ Responsive design

### Backend
✅ FastAPI with automatic OpenAPI docs
✅ Health check endpoints (`/health`, `/db/health`)
✅ Database connection with SQLAlchemy
✅ Alembic for migrations
✅ CORS configured
✅ Environment-based configuration
✅ Type-safe with Pydantic

### DevOps
✅ Docker Compose for local development
✅ PostgreSQL with persistent volumes
✅ Redis for caching
✅ MinIO for S3-compatible storage
✅ Automated setup scripts
✅ Makefile commands
✅ Health checks for all services

## API Endpoints

### Health Checks
- `GET /` - Root endpoint with API info
- `GET /health` - Basic health check
- `GET /db/health` - Database connectivity check
- `GET /docs` - Interactive API documentation (Swagger UI)
- `GET /redoc` - Alternative API docs (ReDoc)
- `GET /openapi.json` - OpenAPI schema

## Available Commands

### Root Level
```bash
make help        # Show available commands
make setup       # Initial setup
make dev         # Start dev servers
make start       # Start services
make stop        # Stop services
make reset       # Reset database
make clean       # Clean build artifacts
```

### Web App (apps/web)
```bash
npm run dev      # Start dev server
npm run build    # Build for production
npm run start    # Start production server
npm run lint     # Run linter
```

### API (apps/api)
```bash
make dev         # Start dev server
make migrate     # Run migrations
make migration   # Create new migration
make test        # Run tests
make lint        # Run linter
```

## Ports

| Service          | Port | URL                              |
|-----------------|------|----------------------------------|
| Web App         | 3000 | http://localhost:3000           |
| API             | 8000 | http://localhost:8000           |
| API Docs        | 8000 | http://localhost:8000/docs      |
| PostgreSQL      | 5432 | localhost:5432                  |
| Redis           | 6379 | localhost:6379                  |
| MinIO API       | 9000 | localhost:9000                  |
| MinIO Console   | 9001 | http://localhost:9001           |

## Environment Files

### apps/web/.env.local
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### apps/api/.env
```env
DATABASE_URL=postgresql://trackwise:trackwise123@localhost:5432/trackwise
REDIS_URL=redis://localhost:6379/0
CORS_ORIGINS=http://localhost:3000,http://localhost:3001
```

See [ENV_SETUP.md](ENV_SETUP.md) for complete details.

## Next Steps

1. **Add Authentication**: Implement user authentication with JWT
2. **Add More Pages**: Tasks, Projects, Calendar, Settings
3. **Implement CRUD**: Create, Read, Update, Delete operations
4. **Add Tests**: Unit tests, integration tests, E2E tests
5. **Add CI/CD**: GitHub Actions, automated deployments
6. **Add Monitoring**: Logging, error tracking, analytics
7. **Add Features**: File upload, real-time updates, notifications

## Development Workflow

1. Start infrastructure: `docker-compose -f infra/docker-compose.yml up -d`
2. Start API: `cd apps/api && make dev`
3. Start Web: `cd apps/web && npm run dev`
4. Make changes and test
5. Create migrations: `cd apps/api && make migration MESSAGE="description"`
6. Run migrations: `cd apps/api && make migrate`
7. Commit and push

## Resources

- [Next.js Docs](https://nextjs.org/docs)
- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [TanStack Query Docs](https://tanstack.com/query/latest)
- [shadcn/ui Docs](https://ui.shadcn.com/)
- [Tailwind CSS Docs](https://tailwindcss.com/)

