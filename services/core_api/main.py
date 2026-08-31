import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from shared.config import settings

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan context manager for startup and shutdown hooks.
    """
    print(f"🚀 Starting {settings.APP_NAME} v{settings.APP_VERSION} [{settings.APP_ENV}]...")
    # In later phases: initialize db connection pool, redis cache verify
    yield
    print(f"🛑 Shutting down {settings.APP_NAME}...")

app = FastAPI(
    title=settings.APP_NAME,
    description="""
    ## AI Resume Optimizer & Candidate Ranking Platform API
    
    A production-oriented AI hiring platform providing:
    * **Resume Ingestion & Parsing**: Extract structured entities from PDF/DOCX resumes.
    * **ATS Scoring Engine**: Multi-dimensional applicant tracking system evaluation.
    * **Candidate Semantic Ranking**: Cosine similarity & multi-factor weighted candidate sorting.
    * **AI Optimization Engine**: OpenAI-powered actionable resume improvements.
    * **Recruiter Pipeline**: Application management & hiring workflow tracking.
    """,
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# CORS Middleware for secure frontend cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS if settings.APP_ENV == "production" else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Performance Request Timing Middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time-Sec"] = f"{process_time:.4f}"
    return response

@app.get("/", tags=["General"])
async def root():
    """Root endpoint returning platform meta information."""
    return {
        "platform": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.APP_ENV,
        "status": "operational",
        "documentation": "/docs",
        "author": "Rohit More"
    }

@app.get("/health", tags=["Monitoring"])
async def health_check():
    """
    Health check endpoint for Docker container probes, load balancers, and monitoring tools.
    """
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "app_env": settings.APP_ENV,
        "version": settings.APP_VERSION,
        "services": {
            "api_gateway": "online",
            "database": "configured",
            "redis_cache": "configured"
        }
    }
