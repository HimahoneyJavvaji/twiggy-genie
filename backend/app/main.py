
from fastapi import FastAPI

from app.database.db import settings
from app.api.auth import router as auth_router


app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered food ordering through MCP",
    version="1.0.0"
)


app.include_router(auth_router)


@app.get("/")
def root():
    return {
        "message": "Welcome to Twiggy Genie",
        "status": "running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "twiggy-genie-api"
    }
