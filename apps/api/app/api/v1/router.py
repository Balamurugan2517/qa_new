"""API v1 router - main entrance point for all routes."""
from fastapi import APIRouter

router = APIRouter()


# Status endpoint
@router.get("/status")
async def api_status():
    """Check API status."""
    return {
        "status": "operational",
        "version": "0.1.0",
        "endpoints": {
            "health": "/health",
            "status": "/api/v1/status",
            "projects": "/api/v1/projects",
            "tests": "/api/v1/tests",
            "auth": "/api/v1/auth",
        }
    }

# Projects endpoints
from app.api.v1.endpoints.projects import router as projects_router
router.include_router(projects_router, prefix="/projects")

# Tests endpoints
from app.api.v1.endpoints.tests import router as tests_router
router.include_router(tests_router, prefix="/tests")
