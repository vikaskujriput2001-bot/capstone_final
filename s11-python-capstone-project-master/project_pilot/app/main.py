"""
Project Pilot - Main Application Entry Point
FastAPI application with modular router structure for AI-driven productivity management
"""
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.config import settings
from app.routers import profile, planner, notification

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan context manager."""
    # Startup
    logger.info("Project Pilot starting up...")
    logger.info(f"Gemini API: {'Available' if settings.GEMINI_API_KEY else 'Not configured'}")
    yield
    # Shutdown
    logger.info("Project Pilot shutting down...")


# Initialize FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description="An AI-driven productivity manager that adapts to your professional identity and real-time availability",
    version=settings.APP_VERSION,
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(profile.router)
app.include_router(planner.router)
app.include_router(notification.router)


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information."""
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "description": "AI-driven Productivity Manager",
        "endpoints": {
            "profile": "/docs#/Profile",
            "planner": "/docs#/Planner",
            "notifications": "/docs#/Notifications"
        },
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION
    }


@app.get("/status", tags=["Status"])
async def status():
    """Service status endpoint."""
    return {
        "service": settings.APP_NAME,
        "running": True,
        "gemini_available": bool(settings.GEMINI_API_KEY),
        "email_configured": bool(settings.SENDER_EMAIL),
        "news_api_configured": bool(settings.NEWS_API_KEY)
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG
    )
