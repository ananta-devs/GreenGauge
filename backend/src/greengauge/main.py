"""GreenGauge FastAPI application – local-first, localhost-only energy tracking service."""

from __future__ import annotations
import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .storage.database import init_db
from .api.routes import system, tasks, sessions, analytics

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize the SQLite database on startup and cleanup orphaned running sessions."""
    init_db()
    # Mark any orphaned running sessions from previous killed processes as failed
    try:
        from .storage.database import SessionLocal
        from .storage.models import TrackingSessionModel
        with SessionLocal() as db:
            orphaned = db.query(TrackingSessionModel).filter(TrackingSessionModel.status == "running").all()
            for s in orphaned:
                s.status = "failed"
            if orphaned:
                db.commit()
    except Exception as exc:
        logger.warning("Failed to clean up orphaned running sessions: %s", exc)
    yield


app = FastAPI(
    title="GreenGauge API",
    description=(
        "Local-first task-specific energy consumption and CO₂ emission tracking platform. "
        "All measurements are performed on the local machine; no data is sent remotely."
    ),
    version="0.2.0",
    lifespan=lifespan,
)

# CORS: allow only localhost origins for security
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",   # Vite dev server
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount routers
app.include_router(system.router, prefix="/api")
app.include_router(tasks.router, prefix="/api")
app.include_router(sessions.router, prefix="/api")
app.include_router(analytics.router, prefix="/api")

# Mount frontend production build if available
frontend_dist = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../../../frontend/dist")
)

if os.path.isdir(frontend_dist):
    app.mount("/", StaticFiles(directory=frontend_dist, html=True), name="static")
else:
    @app.get("/")
    def root():
        return {
            "service": "GreenGauge",
            "version": "0.2.0",
            "docs": "/docs",
            "health": "/api/health",
        }
