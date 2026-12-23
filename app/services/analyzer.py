import json
import logging
import os
import time

import httpx
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import ValidationError

from app.schemas.response import ResumeAnalysis


load_dotenv()

logger = logging.getLogger("resume_analyzer")

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
TIMEOUT_SECONDS = max(
    1,
    int(os.getenv("LLM_TIMEOUT_SECONDS", "30")),
)
MAX_RETRIES = max(
    1,
    int(os.getenv("MAX_RETRIES", "3")),
)
INPUT_COST = float(
    os.getenv("GEMINI_INPUT_COST_PER_1M", "0.30")
)
OUTPUT_COST = float(
    os.getenv("GEMINI_OUTPUT_COST_PER_1M", "2.50")
)


class LLMServiceError(Exception):
    """Safe, client-facing error raised when LLM processing fails."""

    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        self.message = message
        super().__init__(message)


if not API_KEY:
    raise RuntimeError("GEMINI_API_KEY is missing from .env")

client = genai.Client(
    api_key=API_KEY,
    http_options=types.HttpOptions(
        timeout=TIMEOUT_SECONDS * 1000,
    ),
)


def classify_error(error: Exception) -> str:
    """Map provider and parsing exceptions to a small set of error types."""
    message = str(error).lower()

    status = getattr(
        error,
        "status_code",
        getattr(error, "code", None),
    )

    if status == 429 or "429" in message or "resource_exhausted" in message:
        return "rate_limit"

    if isinstance(
        error,
        (
            TimeoutError,
            ConnectionError,
            httpx.TimeoutException,
            httpx.NetworkError,
        ),
    ) or "timeout" in message or "timed out" in message:
        return "timeout"

    if isinstance(
        error,
        (json.JSONDecodeError, ValidationError),
    ):
        return "invalid_json"

    if "json" in message or "empty response" in message:
        return "invalid_json"

    return "unknown"


def calculate_cost(input_tokens: int, output_tokens: int) -> float:
    """Estimate USD cost using configured per-million-token rates."""
    input_cost = (input_tokens / 1_000_000) * INPUT_COST
    output_cost = (output_tokens / 1_000_000) * OUTPUT_COST
    return round(input_cost + output_cost, 8)


def analyze_resume(resume_text: str, job_description: str) -> dict:
    """Analyze a resume with Gemini, retrying failed requests."""
    prompt = f"""
You are an expert AI resume screening assistant.

Compare the resume with the job description.

RESUME:
{resume_text}

JOB DESCRIPTION:
{job_description}

Return a structured JSON response containing:
- candidate_name
- score from 0 to 100
- matched_skills
- missing_skills
- reasoning

Do not invent candidate information.
Return valid JSON only.
"""

    last_error_type = "unknown"

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            logger.info(
                "Gemini attempt %s of %s",
                attempt,
                MAX_RETRIES,
            )

            response = client.models.generate_content(
                model=MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0,
                    response_mime_type="application/json",
                    response_schema=ResumeAnalysis,
                ),
            )

            if not response.text:
                raise ValueError("Gemini returned an empty response")

            result = ResumeAnalysis.model_validate_json(response.text)
            usage = response.usage_metadata

            input_tokens = (
                getattr(usage, "prompt_token_count", 0) or 0
                if usage else 0
            )
            output_tokens = (
                getattr(usage, "candidates_token_count", 0) or 0
                if usage else 0
            )
            thought_tokens = (
                getattr(usage, "thoughts_token_count", 0) or 0
                if usage else 0
            )

            token_usage = {
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "thought_tokens": thought_tokens,
                "total_tokens": (
                    input_tokens + output_tokens + thought_tokens
                ),
            }

            estimated_cost = calculate_cost(
                input_tokens,
                output_tokens + thought_tokens,
            )

            return {
                **result.model_dump(),
                "token_usage": token_usage,
                "estimated_cost_usd": estimated_cost,
            }

        except Exception as error:
            last_error_type = classify_error(error)

            # Log the type, not the raw provider exception or API key.
            logger.warning(
                "LLM failure | Attempt=%s/%s | Type=%s",
                attempt,
                MAX_RETRIES,
                last_error_type,
            )

            if attempt < MAX_RETRIES:
                delay_seconds = 2 ** (attempt - 1)
                logger.info(
                    "Retrying Gemini request in %s seconds",
                    delay_seconds,
                )
                time.sleep(delay_seconds)
                continue

    if last_error_type == "timeout":
        raise LLMServiceError(
            503,
            "The AI service timed out. Please try again.",
        )

    if last_error_type == "rate_limit":
        raise LLMServiceError(
            503,
            "The AI service is currently busy. Please try again later.",
        )

    if last_error_type == "invalid_json":
        raise LLMServiceError(
            502,
            "The AI service returned an invalid response. "
            "Please retry your request.",
        )

    raise LLMServiceError(
        502,
        "Unable to process your resume at this time.",
    )
