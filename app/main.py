
import logging
import os

from fastapi import FastAPI

from app.routes.analyze import router

from app.utils.request_logger import (
    request_logging_middleware
)


os.makedirs("logs", exist_ok=True)


logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s | %(levelname)s | "
        "%(name)s | %(message)s"
    ),
    handlers=[
        logging.FileHandler(
            "logs/api.log",
            encoding="utf-8"
        ),
        logging.StreamHandler()
    ]
)


app = FastAPI(
    title="AI Resume Analyzer API",
    description=(
        "Resume analysis API with Gemini, "
        "error handling, retries and timeouts."
    ),
    version="2.0.0"
)


app.middleware("http")(
    request_logging_middleware
)


app.include_router(router)


@app.get("/")
async def root():

    return {
        "message": "AI Resume Analyzer API",
        "status": "running",
        "docs": "/docs"
    }


@app.get("/health")
async def health():

    return {
        "status": "healthy",
        "service": "Resume Analyzer API"
    }
