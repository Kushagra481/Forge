from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from forge.core.config import settings
from forge.db.session import init_db
from forge.api.v1.routers.repositories import router as repos_router
from forge.api.v1.routers.issues import router as issues_router
from forge.api.v1.routers.runs import router as runs_router
from forge.api.v1.routers.evals import router as evals_router
from forge.api.v1.routers.incidents import router as incidents_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize database tables on startup
    await init_db()
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="FORGE: Enterprise Cost-Conscious Multi-Agent AI Software Engineering Platform",
    openapi_url="/api/v1/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register Router Components under /api/v1
app.include_router(repos_router, prefix="/api/v1")
app.include_router(issues_router, prefix="/api/v1")
app.include_router(runs_router, prefix="/api/v1")
app.include_router(evals_router, prefix="/api/v1")
app.include_router(incidents_router, prefix="/api/v1")

@app.get("/health")
@app.get("/api/v1/health")
async def health_check():
    return {
        "status": "healthy",
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
        "providers": {
            "storage": settings.STORAGE_PROVIDER,
            "queue": settings.QUEUE_PROVIDER,
            "model": settings.MODEL_PROVIDER
        }
    }
