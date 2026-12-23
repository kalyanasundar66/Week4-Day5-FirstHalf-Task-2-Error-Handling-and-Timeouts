# AI Resume Analyzer API – Error Handling and Timeouts

An AI-powered Resume Analyzer API built using **Python, FastAPI, and Google Gemini**. This project focuses on reliable API error handling, LLM timeouts, retry mechanisms, structured responses, request tracking, token usage, and estimated API costs.

**Assignment:** Week 4 – Day 5 – First Half – Task 2: Error Handling and Timeouts

---

## 1. Project Overview

This project extends the AI Resume Analyzer API with robust error handling and timeout management.

The API accepts a resume in PDF or TXT format, or direct resume text, together with a job description. Google Gemini analyzes the resume and returns a structured matching result.

The application handles common failures such as:

- LLM request timeouts.
- Gemini API rate limits.
- Invalid LLM JSON responses.
- Resume token-limit violations.
- Unsupported file types.
- Failed LLM requests after retry attempts.

It also includes a bonus batch-analysis endpoint that processes multiple resumes concurrently while limiting the maximum concurrency.

## 2. Project Objectives

- Implement reliable error handling for LLM requests.
- Configure an LLM request timeout using environment variables.
- Retry failed LLM requests up to three attempts.
- Use exponential backoff between retry attempts.
- Return clear HTTP error responses.
- Handle invalid JSON responses from the LLM.
- Enforce the maximum resume token limit.
- Load the Gemini API key securely from `.env`.
- Never expose API keys in responses or logs.
- Add request IDs to application and request-related logs.
- Track input, output, thinking, and total tokens.
- Calculate estimated Gemini API costs.
- Implement and test the bonus `/analyze-batch` endpoint.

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
│   │
│   ├── main.py
│   │
│   ├── routes/
│   │   ├── __init__.py
│   │   └── analyze.py
│   │
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── response.py
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   └── analyzer.py
│   │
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
| `app/routes/analyze.py` | Implements resume analysis and batch endpoints |
| `app/schemas/response.py` | Defines structured response models |
| `app/services/analyzer.py` | Gemini integration, retry handling, timeout management, and cost estimation |
| `app/utils/request_logger.py` | Generates request IDs and logs request lifecycle events |
| `app/utils/token_counter.py` | Counts resume tokens and enforces token limits |
| `tests/test_failures.py` | Tests timeout, rate limit, invalid JSON, token limit, and unsupported file errors |
| `tests/test_retry.py` | Tests retry behaviour |
| `logs/api.log` | Stores application and request logs |

## 5. Installation and Setup

### Step 1: Clone the Repository

```powershell
git clone https://github.com/kalyanasundar66/Week4-Day5-FirstHalf-Task-2-Error-Handling-and-Timeouts.git

cd Week4-Day5-FirstHalf-Task-2-Error-Handling-and-Timeouts
```

### Step 2: Create a Virtual Environment

```powershell
python -m venv .venv
```

### Step 3: Activate the Virtual Environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### Step 5: Verify Dependencies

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

### Configuration Description

| Variable | Value | Purpose |
|---|---:|---|
| `GEMINI_API_KEY` | Secret | Gemini API authentication |
| `GEMINI_MODEL` | gemini-3.5-flash-lite | Configured LLM |
| `LLM_TIMEOUT_SECONDS` | 30 | Maximum LLM request timeout |
| `MAX_RESUME_TOKENS` | 10000 | Maximum resume token limit |
| `MAX_RETRIES` | 3 | Maximum retry attempts |
| `MAX_BATCH_CONCURRENCY` | 3 | Maximum concurrent batch analyses |
| `GEMINI_INPUT_COST_PER_1M` | 0.30 | Input cost per million tokens |
| `GEMINI_OUTPUT_COST_PER_1M` | 2.50 | Output cost per million tokens |

The `.env.example` file contains the same configuration keys with a placeholder API key.

**Security:**

- API keys are loaded from environment variables.
- The actual `.env` file is excluded from Git.
- API keys are never returned in API responses.
- API keys are not deliberately written to application logs.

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

### 8.1 GET /health

Checks whether the API is running.

**Expected HTTP status:** `200 OK`

Example response:

```json
{
  "status": "healthy",
  "service": "Resume Analyzer API"
}
```

### 8.2 POST /analyze

Analyzes a resume against a job description.

**Request content type:** `multipart/form-data`

| Parameter | Type | Required | Description |
|---|---|---|---|
| `job_description` | String | Yes | Target job description |
| `file` | PDF/TXT | No | Uploaded resume |
| `resume_text` | String | No | Direct resume text |

Provide either an uploaded file or resume text, not both.

### Example response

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

The example is illustrative. Actual results depend on the resume, job description, and Gemini response.

### 8.3 Bonus: POST /analyze-batch

Processes multiple resume files in a single request.

**Features:**

- Accepts multiple resume files.
- Processes resumes concurrently.
- Limits concurrency to three simultaneous analyses.
- Handles individual file failures without stopping the entire batch.
- Returns individual results and errors.
- Associates results with a parent request ID.

**Example batch execution:**

The manual API demonstration processed two PDF files.

| Metric | Result |
|---|---:|
| Total files | 2 |
| Successful files | 2 |
| Failed files | 0 |
| HTTP status | 200 |

One resume received a matching score of 85. The second file was identified as a course curriculum rather than a candidate resume and returned a score of 0.

## 9. Error Handling and Retry Mechanism

The analyzer implements retry handling for transient LLM failures.

### Retry Workflow

1. Receive the resume and job description.
2. Send the request to Gemini.
3. Apply the configured timeout.
4. Detect API errors or invalid responses.
5. Retry eligible failures up to three attempts.
6. Apply exponential backoff between attempts.
7. Return the result when successful.
8. Return a clear HTTP error if all attempts fail.

### Retry Configuration

```env
MAX_RETRIES=3
LLM_TIMEOUT_SECONDS=30
```

The retry delay uses exponential backoff:

```python
time.sleep(2 ** (attempt - 1))
```

### Failure Cases and Expected Responses

| Failure case | HTTP status | Error message |
|---|---:|---|
| LLM timeout | 503 | The AI service timed out. Please try again. |
| LLM rate limit | 503 | The AI service is currently busy. Please try again later. |
| LLM returns invalid JSON | 502 | The AI service returned an invalid response. Please retry your request. |
| Resume exceeds token limit (10,500 tokens) | 413 | Resume exceeds the maximum limit of 10000 tokens. Received 10500 tokens. |
| Unsupported file type (`.docx`) | 415 | Only PDF and TXT resume files are supported. |

These messages are returned without exposing internal provider exception details.

## 10. Token Usage and Estimated Cost

The API returns token usage and estimated cost in the response.

### Token Usage Fields

| Field | Description |
|---|---|
| `input_tokens` | Tokens sent to Gemini |
| `output_tokens` | Tokens generated in the response |
| `thought_tokens` | Gemini reasoning/thinking tokens |
| `total_tokens` | Input, output, and thinking tokens combined |

### Configured Pricing

| Token category | Cost per 1 million tokens |
|---|---:|
| Input | $0.30 |
| Output, including thinking tokens | $2.50 |

### Cost Calculation

```text
Estimated Cost =

(
    Input Tokens × Input Price
    +
    (Output Tokens + Thought Tokens) × Output Price
)
/
1,000,000
```

The implementation uses:

```python
estimated_cost = calculate_cost(
    input_tokens,
    output_tokens + thought_tokens
)
```

The pricing rates are configurable through `.env`. They should be checked against the current official pricing for the selected Gemini model.

### Cost Calculation Verification

Command:

```powershell
python -c "from app.services.analyzer import calculate_cost; print(calculate_cost(1000000, 1000000))"
```

Expected output:

```text
2.8
```

This verifies the calculation using one million input tokens and one million billable output tokens.

## 11. Request ID Logging

Every HTTP request receives a unique request ID.

The request ID is used to correlate:

- Request start.
- Gemini attempt logs.
- Google GenAI SDK logs.
- HTTP client logs.
- Request completion.
- Request failure.

The request ID is also returned in the `X-Request-ID` response header.

### Logging Example

```text
INFO | f9d62035-b896-456e-8f06-a80eac6961b3 | app.utils.request_logger | Request started: POST /analyze-batch

INFO | f9d62035-b896-456e-8f06-a80eac6961b3 | resume_analyzer | Gemini attempt 1 of 3

INFO | f9d62035-b896-456e-8f06-a80eac6961b3 | google_genai.models | AFC is enabled

INFO | f9d62035-b896-456e-8f06-a80eac6961b3 | httpx2 | HTTP Request: POST ... "HTTP/1.1 200 OK"

INFO | f9d62035-b896-456e-8f06-a80eac6961b3 | app.utils.request_logger | Request completed with status 200
```

The same request ID appears across the concurrent Gemini calls belonging to the same batch request.

### Inspect Logs

```powershell
Get-Content .\logs\api.log -Tail 40
```

The log file is stored at:

```text
logs/api.log
```

## 12. Automated Testing

Automated tests are executed using pytest.

### Run Tests

```powershell
python -m pytest -v
```

### Test Cases

| Test | Purpose | Result |
|---|---|---|
| `test_timeout_error` | Verifies timeout handling | PASSED |
| `test_rate_limit_error` | Verifies rate-limit handling | PASSED |
| `test_invalid_json_error` | Verifies invalid JSON handling | PASSED |
| `test_resume_token_limit` | Verifies resume token limit | PASSED |
| `test_unsupported_file` | Verifies unsupported file rejection | PASSED |
| `test_invalid_json_retry` | Verifies retry behaviour | PASSED |

### Actual Test Execution

```text
collected 6 items

tests/test_failures.py::test_timeout_error PASSED
tests/test_failures.py::test_rate_limit_error PASSED
tests/test_failures.py::test_invalid_json_error PASSED
tests/test_failures.py::test_resume_token_limit PASSED
tests/test_failures.py::test_unsupported_file PASSED
tests/test_retry.py::test_invalid_json_retry PASSED

6 passed in 3.40s
```

**Automated test result: 6 passed, 0 failed.**

## 13. Manual API Verification

The application was also tested through Swagger UI.

Swagger URL:

```text
http://127.0.0.1:8000/docs
```

### Verified Scenarios

| Scenario | Verification |
|---|---|
| Application startup | Successful |
| GET `/health` | HTTP 200 |
| Swagger documentation | Accessible |
| PDF resume analysis | Successful |
| Batch PDF analysis | 2 successful, 0 failed |
| Unsupported file | HTTP 415 |
| Invalid resume input | HTTP 400 |
| Resume token limit | HTTP 413 |
| Request ID logging | Verified |
| Gemini token and cost reporting | Verified |

The batch demonstration used the configured Gemini model and returned successful structured responses.

The automated failure tests and retry tests were also executed separately. A previous reviewer test used a fake Gemini server to verify timeout, retry, and concurrency behaviour without making real Gemini calls.

## 14. Final Verification Summary

| Requirement | Status |
|---|---|
| LLM timeout configuration | Completed |
| Retry up to three attempts | Completed |
| Exponential backoff | Completed |
| Friendly timeout error | Verified |
| Friendly rate-limit error | Verified |
| Invalid JSON handling | Verified |
| Resume token-limit validation | Verified |
| Unsupported file validation | Verified |
| Request ID logging | Verified |
| Gemini input/output pricing | Verified |
| Thinking-token cost calculation | Updated |
| Batch analysis endpoint | Implemented and demonstrated |
| Automated pytest suite | 6 passed |

## 15. Security Considerations

- API key is loaded from `.env`.
- `.env` is excluded from Git tracking.
- API keys are not returned in JSON responses.
- Provider exception details are not exposed to API clients.
- Uploaded resume files are validated.
- Resume contents are transmitted to Google Gemini for processing.
- Only process resumes you are authorized to use.

## 16. Future Improvements

- Add OCR support for scanned resumes.
- Expand automated integration tests.
- Add API authentication and authorization.
- Add persistent storage for analysis results.
- Improve resume matching evaluation.
- Add fairness and consistency auditing.
- Add monitoring and performance metrics.

## 17. Author

**Kalyana Sundar**

GitHub:

https://github.com/kalyanasundar66

### Project Repository

https://github.com/kalyanasundar66/Week4-Day5-FirstHalf-Task-2-Error-Handling-and-Timeouts

---

## 18. Conclusion

The AI Resume Analyzer API demonstrates reliable integration of FastAPI with Google Gemini.

The project implements LLM timeout management, retry mechanisms, exponential backoff, structured error responses, token-limit validation, request ID logging, and estimated API cost reporting.

The bonus batch endpoint supports concurrent resume analysis with controlled concurrency and individual failure handling.

The automated test suite completed successfully with six passing tests.

**Project:** Week 4 – Day 5 – First Half – Task 2: Error Handling and Timeouts

**Status:** Implementation and automated tests completed.