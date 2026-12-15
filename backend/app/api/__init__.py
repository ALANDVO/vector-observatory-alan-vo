"""Backend API package."""

from app.api.github_issue import router as github_issue_router
from app.api.health import router as health_router
from app.api.plugins import router as plugins_router
from app.api.quality_analysis import router as quality_analysis_router

__all__ = ["health_router", "plugins_router", "quality_analysis_router", "github_issue_router"]
