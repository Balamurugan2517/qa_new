"""Main FastAPI application for Universal Website Testing Platform."""
from contextlib import asynccontextmanager
from datetime import datetime, timezone
import os

try:
    from opentelemetry import _logs as _otel_logs

    _orig_get_logger = _otel_logs.get_logger

    def _safe_get_logger(*args, **kwargs):
        try:
            return _orig_get_logger(*args, **kwargs)
        except TypeError:
            return _orig_get_logger(args[0]) if args else _orig_get_logger("app")

    _otel_logs.get_logger = _safe_get_logger
except Exception:
    pass

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from app.api.v1 import router as api_router
from app.core.errors import register_exception_handlers
from app.core.seed import seed_database


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Initialize database and seed baseline 73-test catalogue on startup."""
    seed_database()
    yield


app = FastAPI(
    title="Universal Website Testing Platform API",
    description="API for automated website testing, quality assurance, and defect management",
    version="0.2.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    lifespan=lifespan,
)

register_exception_handlers(app)

# CORS setup for Next.js frontend and Vercel
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "https://*.vercel.app",
        os.getenv("FRONTEND_URL", "http://localhost:3000"),
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router, prefix="/api/v1")


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "version": "0.2.0",
    }


@app.get("/")
async def root():
    return {"message": "UWTP API is running"}


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8011, reload=True)