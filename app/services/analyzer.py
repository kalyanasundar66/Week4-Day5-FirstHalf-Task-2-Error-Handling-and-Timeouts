
import os
import json
import time
import logging
import httpx

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import ValidationError

from app.schemas.response import ResumeAnalysis


load_dotenv()

logger = logging.getLogger("resume_analyzer")


API_KEY = os.getenv("GEMINI_API_KEY")

MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)

TIMEOUT_SECONDS = int(
    os.getenv("LLM_TIMEOUT_SECONDS", "30")
)

MAX_RETRIES = int(
    os.getenv("MAX_RETRIES", "3")
)

INPUT_COST = float(
    os.getenv("GEMINI_INPUT_COST_PER_1M", "0.10")
)

OUTPUT_COST = float(
    os.getenv("GEMINI_OUTPUT_COST_PER_1M", "0.40")
)


class LLMServiceError(Exception):

    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        self.message = message
        super().__init__(message)


if not API_KEY:
    raise RuntimeError(
        "GEMINI_API_KEY is missing from .env"
    )


client = genai.Client(
    api_key=API_KEY,
    http_options=types.HttpOptions(
        timeout=TIMEOUT_SECONDS * 1000
    )
)



def classify_error(error):

    message = str(error).lower()

    status = getattr(
        error,
        "status_code",
        getattr(error, "code", None)
    )

    if status == 429 or "429" in message:
        return "rate_limit"

    if isinstance(
        error,
        (
            TimeoutError,
            ConnectionError,
            httpx.TimeoutException,
            httpx.NetworkError
        )
    ) or "timeout" in message or "timed out" in message:
        return "timeout"

    if isinstance(
        error,
        (json.JSONDecodeError, ValidationError)
    ):
        return "invalid_json"

    if "json" in message or "empty response" in message:
        return "invalid_json"

    return "unknown"



def calculate_cost(input_tokens, output_tokens):

    input_cost = (
        input_tokens / 1_000_000
    ) * INPUT_COST

    output_cost = (
        output_tokens / 1_000_000
    ) * OUTPUT_COST

    return round(input_cost + output_cost, 8)


def analyze_resume(resume_text, job_description):

    prompt = f"""
    You are an expert AI resume screening assistant.

    Compare the resume with the job description.

    RESUME:
    {resume_text}

    JOB DESCRIPTION:
    {job_description}

    Return:
    - candidate_name
    - score from 0 to 100
    - matched_skills
    - missing_skills
    - reasoning

    Do not invent candidate information.
    Return valid JSON only.
    """

    for attempt in range(1, MAX_RETRIES + 1):

        try:

            logger.info(
                "Gemini attempt %s of %s",
                attempt,
                MAX_RETRIES
            )

            response = client.models.generate_content(
                model=MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0,
                    response_mime_type="application/json",
                    response_schema=ResumeAnalysis
                )
            )

            if not response.text:
                raise ValueError(
                    "Gemini returned an empty response"
                )

            result = ResumeAnalysis.model_validate_json(
                response.text
            )

            usage = response.usage_metadata

            input_tokens = (
                usage.prompt_token_count or 0
                if usage else 0
            )

            output_tokens = (
                usage.candidates_token_count or 0
                if usage else 0
            )

            thought_tokens = (
                usage.thoughts_token_count or 0
                if usage else 0
            )

            token_usage = {
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "thought_tokens": thought_tokens,
                "total_tokens": (
                    input_tokens +
                    output_tokens +
                    thought_tokens
                )
            }

            estimated_cost = calculate_cost(
                input_tokens,
                 output_tokens + thought_tokens
            )

            return {
                **result.model_dump(),
                "token_usage": token_usage,
                "estimated_cost_usd": estimated_cost
            }

        except Exception as error:

            error_type = classify_error(error)

            logger.warning(
                "LLM failure | Attempt=%s | Type=%s",
                attempt,
                error_type
            )

            if attempt < MAX_RETRIES:

                time.sleep(2 ** (attempt - 1))
                continue

            if error_type == "timeout":

                raise LLMServiceError(
                    503,
                    "The AI service timed out. Please try again."
                )

            if error_type == "rate_limit":

                raise LLMServiceError(
                    503,
                    "The AI service is currently busy. "
                    "Please try again later."
                )

            if error_type == "invalid_json":

                raise LLMServiceError(
                    502,
                    "The AI service returned an invalid response. "
                    "Please retry your request."
                )

            raise LLMServiceError(
                502,
                "Unable to process your resume at this time."
            )
