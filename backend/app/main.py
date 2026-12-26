
from fastapi import FastAPI
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import Base, SessionLocal, engine
from app.core.rate_limiter import limiter

from app.models.revoked_token import RevokedToken

from app.api.routes import router
from app.api.auth_routes import router as auth_router

from app.services.agent_service import seed_agents
from bootstrap_admin import bootstrap_admin


# Initialize database tables
Base.metadata.create_all(bind=engine)


# Initialize standard agents and bootstrap admin
with SessionLocal() as db:
    seed_agents(db)
    bootstrap_admin(db)


# Create FastAPI application
app = FastAPI(
    title="NEXORA API",
    version="1.1.0",
    description="Multi-agent AI operating system API"
)


# Rate limiting
app.state.limiter = limiter

app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://nexora-frontend-d9t.pages.dev",
        settings.frontend_origin,
        "http://127.0.0.1:5173",
        "http://localhost:5173",
        "https://splendid-macaron-77cff8.netlify.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routers
app.include_router(router)
app.include_router(auth_router)


# Root endpoint
@app.get("/")
def root():
    return {
        "message": "NEXORA API is running",
        "docs": "/docs"
    }

