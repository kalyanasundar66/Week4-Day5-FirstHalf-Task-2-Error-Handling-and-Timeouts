

# AI Resume Analyzer API – Error Handling and Timeouts

An AI-powered Resume Analyzer API built using **Python, FastAPI, and Google Gemini**. This project demonstrates reliable API error handling, LLM timeouts, retry mechanisms, structured responses, request tracking, token usage, estimated API costs, and concurrent batch processing.

**Assignment:** Week 4 – Day 5 – First Half – Task 2: Error Handling and Timeouts

---

## 1. Project Overview

The API accepts a resume in PDF or TXT format, or direct resume text, together with a job description. Google Gemini analyzes the resume and returns a structured matching result.

The application handles common failures, including:

- LLM request timeouts.
- Gemini API rate limits.
- Invalid LLM JSON responses.
- Resume token-limit violations.
- Unsupported file types.
- LLM failures after retry attempts.

The bonus `/analyze-batch` endpoint processes multiple resumes concurrently while enforcing a configurable concurrency limit.

## 2. Project Objectives

- Configure a timeout for Gemini requests.
- Retry failed LLM requests up to three attempts.
- Apply exponential backoff between retry attempts.
- Return clear HTTP error responses.
- Handle invalid JSON returned by the LLM.
- Enforce the maximum resume token limit.
- Load the Gemini API key securely from `.env`.
- Avoid exposing API keys in responses or logs.
- Assign a request ID to each API request and include it in logs.
- Track input, output, thinking, and total token usage.
- Calculate estimated Gemini API costs.
- Implement and test the bonus batch-analysis endpoint.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3 | Application development |
| FastAPI | REST API framework |
| Google Gemini API | AI-powered resume analysis |
| Google GenAI SDK | Gemini integration |
| Pydantic | Structured response validation |
| PyMuPDF | PDF text extraction |
| tiktoken | Approximate resume token counting |
| Uvicorn | ASGI server |
| python-dotenv | Environment configuration |
| python-multipart | File upload support |
| pytest | Automated testing |
| httpx | HTTP testing |

**Configured Gemini model:** `gemini-3.5-flash-lite`

## 4. Project Structure

```text
Error Handling and Timeouts/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── routes/
│   │   ├── __init__.py
│   │   └── analyze.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── response.py
│   ├── services/
│   │   ├── __init__.py
│   │   └── analyzer.py
│   └── utils/
│       ├── __init__.py
│       ├── request_logger.py
│       └── token_counter.py
│
├── tests/
│   ├── __init__.py
│   ├── test_failures.py
│   └── test_retry.py
│
├── logs/
│   └── api.log
│
├── manual_failure_check.py
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

### Module Responsibilities

| File | Responsibility |
|---|---|
| `app/main.py` | Initializes FastAPI, configures logging, and registers middleware and routes |
| `app/routes/analyze.py` | Implements resume analysis and batch-analysis endpoints |
| `app/schemas/response.py` | Defines structured response models |
| `app/services/analyzer.py` | Gemini integration, retry handling, timeout management, and cost estimation |
| `app/utils/request_logger.py` | Generates request IDs and logs request lifecycle events |
| `app/utils/token_counter.py` | Counts resume tokens and enforces the token limit |
| `tests/test_failures.py` | Tests timeout, rate-limit, invalid-JSON, token-limit, and unsupported-file error handling |
| `tests/test_retry.py` | Tests retry attempts and backoff behaviour |
| `manual_failure_check.py` | Manually exercises API error responses using controlled local failure simulations |
| `logs/api.log` | Stores application and request logs |

## 5. Installation and Setup

### Step 1: Clone the repository

```powershell
git clone https://github.com/kalyanasundar66/Week4-Day5-FirstHalf-Task-2-Error-Handling-and-Timeouts.git

cd Week4-Day5-FirstHalf-Task-2-Error-Handling-and-Timeouts
```

### Step 2: Create a virtual environment

```powershell
python -m venv .venv
```

### Step 3: Activate the virtual environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### Step 5: Verify dependencies

```powershell
python -c "import fastapi, google.genai, fitz, tiktoken, pytest; print('Dependencies installed successfully')"
```

## 6. Environment Configuration

Create a `.env` file in the project root.

```env
GEMINI_API_KEY=your_actual_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite

LLM_TIMEOUT_SECONDS=30
MAX_RESUME_TOKENS=10000
MAX_RETRIES=3
MAX_BATCH_CONCURRENCY=3

GEMINI_INPUT_COST_PER_1M=0.30
GEMINI_OUTPUT_COST_PER_1M=2.50
```

Use your own Gemini API key locally. Do not commit `.env` or share the key.

### Configuration Description

| Variable | Value | Purpose |
|---|---:|---|
| `GEMINI_API_KEY` | Secret | Gemini API authentication |
| `GEMINI_MODEL` | `gemini-3.5-flash-lite` | Configured LLM |
| `LLM_TIMEOUT_SECONDS` | `30` | Maximum LLM request timeout |
| `MAX_RESUME_TOKENS` | `10000` | Maximum resume token limit |
| `MAX_RETRIES` | `3` | Maximum retry attempts |
| `MAX_BATCH_CONCURRENCY` | `3` | Maximum concurrent batch analyses |
| `GEMINI_INPUT_COST_PER_1M` | `0.30` | Configured input price per million tokens |
| `GEMINI_OUTPUT_COST_PER_1M` | `2.50` | Configured output price per million tokens |

The `.env.example` file contains the same configuration keys and a placeholder API key.

### Security

- API keys are loaded from environment variables.
- The actual `.env` file is excluded from Git.
- API keys are not returned in API responses.
- API keys are not written to application logs.
- Provider exception details are not exposed to API clients.

## 7. Running the Application

Start the FastAPI server:

```powershell
uvicorn app.main:app --reload
```

### Application URLs

| Endpoint | URL |
|---|---|
| Root | http://127.0.0.1:8000/ |
| Health check | http://127.0.0.1:8000/health |
| Swagger documentation | http://127.0.0.1:8000/docs |
| OpenAPI JSON | http://127.0.0.1:8000/openapi.json |

## 8. API Endpoints

### 8.1 `GET /health`

Checks whether the API is running.

**Expected HTTP status:** `200 OK`

Example response:

```json
{
  "status": "healthy",
  "service": "Resume Analyzer API"
}
```

### 8.2 `POST /analyze`

Analyzes a resume against a job description.

**Request content type:** `multipart/form-data`

| Parameter | Type | Required | Description |
|---|---|---|---|
| `job_description` | String | Yes | Target job description |
| `file` | PDF/TXT | No | Uploaded resume |
| `resume_text` | String | No | Direct resume text |

Provide either an uploaded file or resume text, not both.

Example response:

```json
{
  "candidate_name": "John Smith",
  "score": 78,
  "matched_skills": [
    "Python",
    "FastAPI",
    "SQL"
  ],
  "missing_skills": [
    "Docker",
    "Kubernetes"
  ],
  "reasoning": "The candidate demonstrates relevant Python and API development skills.",
  "token_usage": {
    "input_tokens": 1200,
    "output_tokens": 150,
    "thought_tokens": 0,
    "total_tokens": 1350
  },
  "estimated_cost_usd": 0.000735,
  "request_id": "example-request-id"
}
```

The response is illustrative. Actual results depend on the supplied resume, job description, and Gemini response.

### 8.3 `POST /analyze-batch` — Bonus

Processes multiple resume files in a single request.

**Features:**

- Accepts multiple resume files.
- Processes resumes concurrently.
- Limits concurrency to the configured maximum (default: three).
- Handles individual file failures without stopping the entire batch.
- Returns individual results and errors.
- Associates results with a parent request ID.

**Recorded batch demonstration:**

| Metric | Result |
|---|---:|
| Total files | 2 |
| Successful files | 2 |
| Failed files | 0 |
| HTTP status | 200 |

One resume received a matching score of 85. The second file was identified as a course curriculum rather than a candidate resume and returned a score of 0.

## 9. Error Handling, Timeout, and Retry Mechanism

The analyzer configures a timeout for Gemini requests and retries eligible failures.

### Retry workflow

1. Receive the resume and job description.
2. Send the request to Gemini.
3. Apply the configured request timeout.
4. Detect a timeout, rate limit, invalid response, or other provider failure.
5. Retry eligible failures up to the configured maximum of three attempts.
6. Apply exponential backoff between retry attempts.
7. Return the analysis if a request succeeds.
8. If all attempts fail, return a friendly HTTP error response.

### Retry configuration

```env
MAX_RETRIES=3
LLM_TIMEOUT_SECONDS=30
```

The exponential backoff delay is calculated as:

```python
time.sleep(2 ** (attempt - 1))
```

For three attempts, the delays between attempts are:

- First retry delay: 1 second.
- Second retry delay: 2 seconds.

### Failure cases and expected responses

| Failure case | HTTP status | Client-facing message |
|---|---:|---|
| LLM timeout | 503 | The AI service timed out. Please try again. |
| LLM rate limit | 503 | The AI service is currently busy. Please try again later. |
| LLM returns invalid JSON | 502 | The AI service returned an invalid response. Please retry your request. |
| Resume exceeds token limit | 413 | Resume exceeds the maximum limit of 10000 tokens. |
| Unsupported file type | 415 | Only PDF and TXT resume files are supported. |

Provider exception details are not returned to the client.

### Special-token handling in resume token counting

The token counter uses the `cl100k_base` encoding.

To prevent text containing special-token-looking strings such as `<|endoftext|>` from raising a tokenizer error, the encoding call uses `disallowed_special=()`.

```python
def count_tokens(text: str) -> int:
    encoding = tiktoken.get_encoding("cl100k_base")
    return len(
        encoding.encode(
            text,
            disallowed_special=(),
        )
    )
```

This allows the token counter to process the text normally before applying the configured maximum resume token limit.

## 10. Token Usage and Estimated Cost

The API response includes token usage and an estimated cost.

### Token usage fields

| Field | Description |
|---|---|
| `input_tokens` | Tokens sent to Gemini |
| `output_tokens` | Tokens generated in the response |
| `thought_tokens` | Gemini reasoning/thinking tokens, when provided |
| `total_tokens` | Total token usage reported by the model |

### Configured pricing values

| Token category | Configured cost per 1 million tokens |
|---|---:|
| Input | $0.30 |
| Output, including thinking tokens | $2.50 |

These are configurable estimate rates, not a guarantee of current provider pricing. Check the official pricing for the selected model before relying on the estimate.

### Cost calculation

```text
Estimated Cost (USD) =
(
    Input Tokens × Input Price
    +
    (Output Tokens + Thought Tokens) × Output Price
)
÷ 1,000,000
```

The implementation passes output and thinking tokens together to the cost calculation:

```python
estimated_cost = calculate_cost(
    input_tokens,
    output_tokens + thought_tokens
)
```

### Cost calculation verification

Run:

```powershell
python -c "from app.services.analyzer import calculate_cost; print(calculate_cost(1000000, 1000000))"
```

Expected output with the configured rates:

```text
2.8
```

This checks the calculation for one million input tokens and one million billable output/thinking tokens.

## 11. Request ID Logging

Every HTTP request receives a unique request ID.

The ID helps correlate:

- Request start and completion.
- Gemini attempt logs.
- Provider and HTTP client logs.
- Request failures.

The request ID is also returned in the `X-Request-ID` response header.

Example log format:

```text
INFO | f9d62035-b896-456e-8f06-a80eac6961b3 | app.utils.request_logger | Request started: POST /analyze
INFO | f9d62035-b896-456e-8f06-a80eac6961b3 | resume_analyzer | Gemini attempt 1 of 3
INFO | f9d62035-b896-456e-8f06-a80eac6961b3 | app.utils.request_logger | Request completed with status 200
```

The example illustrates how a request ID can be used to correlate log entries.

Inspect recent logs:

```powershell
Get-Content .\logs\api.log -Tail 40
```

Log file:

```text
logs/api.log
```

## 12. Automated Testing

Run the automated test suite from the project root:

```powershell
python -m pytest -v
```

### Test coverage

| Test | Purpose |
|---|---|
| `test_timeout_error` | Checks API handling of a simulated timeout failure |
| `test_rate_limit_error` | Checks API handling of a simulated rate-limit failure |
| `test_invalid_json_error` | Checks API handling of an invalid-JSON failure |
| `test_resume_token_limit` | Checks rejection when the resume exceeds the token limit |
| `test_unsupported_file` | Checks rejection of an unsupported file type |
| `test_invalid_json_retry` | Checks that invalid JSON triggers the configured retry attempts and backoff |

### Recorded test result

```text
collected 6 items

tests/test_failures.py::test_timeout_error PASSED
tests/test_failures.py::test_rate_limit_error PASSED
tests/test_failures.py::test_invalid_json_error PASSED
tests/test_failures.py::test_resume_token_limit PASSED
tests/test_failures.py::test_unsupported_file PASSED
tests/test_retry.py::test_invalid_json_retry PASSED

6 passed in 3.54s
```

**Recorded result: 6 passed, 0 failed.**

The timeout, rate-limit, and invalid-JSON tests use simulated failures. The retry test simulates an invalid provider response and verifies the retry behaviour.

## 13. Manual API Verification

The API was exercised through Swagger UI and through a local manual failure-check script.

Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

### Recorded Swagger checks

| Scenario | Recorded result |
|---|---|
| Application startup | Successful |
| `GET /health` | HTTP 200 |
| Swagger documentation | Accessible |
| PDF resume analysis | Successful |
| Batch PDF analysis | 2 successful, 0 failed |
| Unsupported file upload | HTTP 415 |
| Invalid resume input | HTTP 400 |
| Resume token-limit violation | HTTP 413 |
| Request ID logging | Verified |
| Gemini token and cost reporting | Verified |

The token-limit test used a resume text containing 37,500 tokens and returned HTTP 413.

### Manual failure checks

The following three additional API checks were executed using `manual_failure_check.py`.

The script used FastAPI `TestClient` and controlled local failure simulations. It replaced the route's LLM analysis call with a predefined `LLMServiceError` to verify the API's HTTP responses and request ID handling.

| Failure case | Status code | Message | Result |
|---|---:|---|---|
| Timeout | 503 | The AI service timed out. Please try again. | Passed |
| Rate limit | 503 | The AI service is currently busy. Please try again later. | Passed |
| Invalid JSON | 502 | The AI service returned an invalid response. Please retry your request. | Passed |
| Resume exceeds token limit | 413 | Resume exceeds the maximum limit of 10000 tokens. | Passed |
| Unsupported file type | 415 | Only PDF and TXT resume files are supported. | Passed |

The three LLM failure checks returned the expected client-facing messages and included the `X-Request-ID` response header.

**Manual failure-check result: 5 scenarios passed.**

The timeout, rate-limit, and invalid-JSON checks are controlled local simulations, not actual failures reproduced against the live Gemini service.

## 14. Verification Summary

| Requirement | Status |
|---|---|
| LLM timeout configuration | Implemented |
| Retry up to three attempts | Implemented and tested |
| Exponential backoff | Implemented and tested |
| Friendly timeout response | Verified with simulated failure |
| Friendly rate-limit response | Verified with simulated failure |
| Invalid JSON handling | Verified with simulated failure and retry test |
| Resume token-limit validation | Verified with automated test and Swagger |
| Special-token text handling | Verified |
| Unsupported file validation | Verified with automated test and Swagger |
| Request ID logging | Verified |
| Gemini input/output pricing configuration | Implemented |
| Thinking-token cost calculation | Implemented |
| Batch-analysis endpoint | Implemented and demonstrated |
| Automated pytest suite | 6 passed |
| Manual failure checks | 5 scenarios passed |

## 15. Security Considerations

- The Gemini API key is loaded from `.env`.
- `.env` is excluded from Git tracking.
- API keys are not returned in JSON responses.
- Provider exception details are not exposed to API clients.
- Uploaded resume files are validated.
- Resume contents are sent to Google Gemini for processing.
- Only process resumes you are authorized to use.
- Do not commit real API keys, private resumes, or other sensitive data.

## 16. Future Improvements

- Add OCR support for scanned resumes.
- Expand automated integration tests.
- Add API authentication and authorization.
- Add persistent storage for analysis results.
- Improve resume-matching evaluation.
- Add fairness and consistency auditing.
- Add monitoring and performance metrics.

## 17. Author

**Kalyana Sundar**

GitHub:  
https://github.com/kalyanasundar66

### Project Repository

https://github.com/kalyanasundar66/Week4-Day5-FirstHalf-Task-2-Error-Handling-and-Timeouts

## 18. Conclusion

The AI Resume Analyzer API demonstrates integration of FastAPI with Google Gemini and includes timeout management, retry mechanisms, exponential backoff, structured error responses, token-limit validation, special-token handling, request ID logging, and estimated API cost reporting.

The bonus batch endpoint supports concurrent resume analysis with controlled concurrency and individual failure handling.

The project has six passing automated tests and five manually verified failure scenarios, including controlled simulations for LLM timeout, rate limit, and invalid JSON responses.

**Project:** Week 4 – Day 5 – First Half – Task 2: Error Handling and Timeouts  
**Status:** Implementation, automated tests, and recorded manual verification completed.