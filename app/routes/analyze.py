
import asyncio
import os
import logging
from pathlib import Path

import pymupdf
from fastapi import APIRouter, UploadFile, File, Form, HTTPException

from app.services.analyzer import analyze_resume, LLMServiceError
from app.utils.token_counter import validate_resume_token_limit
from app.utils.request_logger import get_request_id

router = APIRouter()
logger = logging.getLogger("resume_analyzer")

MAX_FILE_SIZE = 5 * 1024 * 1024
ALLOWED_EXTENSIONS = {".pdf", ".txt"}
MAX_BATCH_CONCURRENCY = int(
    os.getenv("MAX_BATCH_CONCURRENCY", "3")
)

semaphore = asyncio.Semaphore(MAX_BATCH_CONCURRENCY)


def extract_resume_text(filename: str, file_bytes: bytes) -> str:
    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail="Only PDF and TXT resume files are supported."
        )

    if not file_bytes:
        raise HTTPException(
            status_code=400,
            detail="The uploaded resume is empty."
        )

    if extension == ".txt":
        try:
            text = file_bytes.decode("utf-8")
        except UnicodeDecodeError:
            raise HTTPException(
                status_code=400,
                detail="The TXT file must use UTF-8 encoding."
            )
    else:
        try:
           with pymupdf.open(
    stream=file_bytes,
    filetype="pdf"
) as document:
                text = "\n".join(
                    page.get_text() for page in document
                )
        except Exception:
            raise HTTPException(
                status_code=400,
                detail="Unable to read PDF. The file may be corrupt."
            )

    text = text.strip()

    if not text:
        raise HTTPException(
            status_code=400,
            detail="No readable text found in the resume. Scanned PDFs require OCR."
        )

    try:
        validate_resume_token_limit(text)
    except ValueError as error:
        raise HTTPException(
            status_code=413,
            detail=str(error)
        )

    return text


async def process_analysis(resume_text: str, job_description: str):
    request_id = get_request_id()

    try:
        result = await asyncio.to_thread(
            analyze_resume,
            resume_text,
            job_description
        )

        return {
            **result,
            "request_id": request_id
        }

    except LLMServiceError as error:
        logger.warning(
            "Analysis failed | Request ID=%s | Status=%s",
            request_id,
            error.status_code
        )
        raise HTTPException(
            status_code=error.status_code,
            detail=error.message
        )


@router.post("/analyze")
async def analyze_endpoint(
    job_description: str = Form(...),
    file: UploadFile | None = File(default=None),
    resume_text: str | None = Form(default=None)
):
    if not job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description cannot be empty."
        )

    # Require either a file or text
    if file is None and not resume_text:
        raise HTTPException(
            status_code=400,
            detail="Upload a resume file or provide resume text."
        )

    if file is not None and resume_text:
        raise HTTPException(
            status_code=400,
            detail="Provide either a resume file or resume text, not both."
        )

    # Process uploaded file
    if file is not None:

        filename = file.filename or "resume"
        extension = Path(filename).suffix.lower()

        if extension not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=415,
                detail="Only PDF and TXT resume files are supported."
            )

        file_bytes = await file.read(MAX_FILE_SIZE + 1)

        if len(file_bytes) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Resume file exceeds the 5 MB limit."
            )

        resume_content = extract_resume_text(
            filename,
            file_bytes
        )

    # Process text input
    else:
        resume_content = resume_text.strip()

        if not resume_content:
            raise HTTPException(
                status_code=400,
                detail="The resume text is empty."
            )

        try:
            validate_resume_token_limit(resume_content)
        except ValueError as error:
            raise HTTPException(
                status_code=413,
                detail=str(error)
            )

    logger.info(
        "Starting resume analysis | Request ID=%s",
        get_request_id()
    )

    return await process_analysis(
        resume_content,
        job_description.strip()
    )


@router.post("/analyze-batch")
async def analyze_batch(
    files: list[UploadFile] = File(...),
    job_description: str = Form(...)
):
    if not job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description cannot be empty."
        )

    if not files:
        raise HTTPException(
            status_code=400,
            detail="Upload at least one resume."
        )

    async def process_one(file: UploadFile):
        filename = file.filename or "resume"

        async with semaphore:
            try:
                extension = Path(filename).suffix.lower()

                if extension not in ALLOWED_EXTENSIONS:
                    raise HTTPException(
                        status_code=415,
                        detail="Only PDF and TXT files are supported."
                    )

                file_bytes = await file.read(MAX_FILE_SIZE + 1)

                if len(file_bytes) > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="Resume file exceeds the 5 MB limit."
                    )

                resume_text = extract_resume_text(
                    filename,
                    file_bytes
                )

                result = await process_analysis(
                    resume_text,
                    job_description.strip()
                )

                return {
                    "filename": filename,
                    "status": "success",
                    "result": result
                }

            except HTTPException as error:
                return {
                    "filename": filename,
                    "status": "failed",
                    "error": error.detail,
                    "status_code": error.status_code
                }

            except Exception:
                logger.exception(
                    "Batch processing failed | File=%s",
                    filename
                )
                return {
                    "filename": filename,
                    "status": "failed",
                    "error": "Unexpected error while processing this resume."
                }

    results = await asyncio.gather(
        *(process_one(file) for file in files)
    )

    return {
        "request_id": get_request_id(),
        "total_files": len(files),
        "successful": sum(
            item["status"] == "success" for item in results
        ),
        "failed": sum(
            item["status"] == "failed" for item in results
        ),
        "results": results
    }
