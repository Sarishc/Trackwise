from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import health, cases, tasks, oauth, artifacts, sync, case_artifacts
from app.core.config import settings

app = FastAPI(
    title="Trackwise API",
    description="LifeOps Autopilot Backend API",
    version="1.0.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router)
app.include_router(cases.router, prefix="/api/v1")
app.include_router(tasks.router, prefix="/api/v1")
app.include_router(oauth.router)
app.include_router(artifacts.router, prefix="/api/v1")
app.include_router(sync.router, prefix="/api/v1")
app.include_router(case_artifacts.router, prefix="/api/v1")


@app.get("/")
async def root():
    return {
        "message": "Welcome to Trackwise API",
        "docs": "/docs",
        "health": "/health",
        "api": "/api/v1",
        "oauth": "/oauth",
    }

