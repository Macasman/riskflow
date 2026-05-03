from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
import uuid

from .core.config import settings
from .core.database import engine, Base
from .core.logging import setup_logging, set_correlation_id, reset_correlation_id
from .api import auth_routes, event_routes, rule_routes, case_routes, dashboard_routes
from .api import admin_routes

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    logger.info(f"Starting {settings.APP_NAME}")
    yield
    logger.info(f"Shutting down {settings.APP_NAME}")

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description="Antifraude/Event-driven platform",
    version="1.0.0",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Middleware to set correlation_id
@app.middleware("http")
async def correlation_id_middleware(request: Request, call_next):
    """Add correlation_id to each request"""
    correlation_id = request.headers.get("X-Correlation-ID", str(uuid.uuid4()))
    set_correlation_id(correlation_id)
    
    response = await call_next(request)
    response.headers["X-Correlation-ID"] = correlation_id
    
    reset_correlation_id()
    return response

# Include routers
app.include_router(auth_routes.router)
app.include_router(event_routes.router)
app.include_router(rule_routes.router)
app.include_router(case_routes.router)
app.include_router(dashboard_routes.router)
app.include_router(admin_routes.router)

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "ok", "app": settings.APP_NAME}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
    )
