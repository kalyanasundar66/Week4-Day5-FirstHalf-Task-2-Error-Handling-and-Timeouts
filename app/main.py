
import logging
import os

from fastapi import FastAPI

from app.routes.analyze import router
from app.utils.request_logger import (
    request_logging_middleware,
    get_request_id,
)


# Create logs directory
os.makedirs("logs", exist_ok=True)


# Add request ID to every log record
class RequestIdFilter(logging.Filter):

    def filter(self, record):
        record.request_id = get_request_id()
        return True


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s | %(levelname)s | "
        "%(request_id)s | %(name)s | %(message)s"
    ),
    handlers=[
        logging.FileHandler(
            "logs/api.log",
            encoding="utf-8"
        ),
        logging.StreamHandler()
    ]
)


# Attach request ID filter to all root handlers
for handler in logging.getLogger().handlers:
    handler.addFilter(RequestIdFilter())


# Initialize FastAPI application
app = FastAPI(
    title="AI Resume Analyzer API",
    description=(
        "Resume analysis API with Gemini, "
        "error handling, retries and timeouts."
    ),
    version="2.0.0"
)


# Register request logging middleware
app.middleware("http")(
    request_logging_middleware
)


# Register API routes
app.include_router(router)


# Root endpoint
@app.get("/")
async def root():

    return {
        "message": "AI Resume Analyzer API",
        "status": "running",
        "docs": "/docs"
    }


# Health check endpoint
@app.get("/health")
async def health():

    return {
        "status": "healthy",
        "service": "Resume Analyzer API"
    }
