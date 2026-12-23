# AI Resume Analyzer – Error Handling and Timeouts

A FastAPI-based AI Resume Analyzer that uses Google Gemini to evaluate resumes against job descriptions. This project focuses on reliable API behaviour, input validation, LLM error handling, retries, timeout management, token usage, cost estimation, and batch processing.

## 1. Project Overview

The application accepts a resume as a PDF file, TXT file, or plain text and compares it with a supplied job description.

It returns:
- Candidate name
- Resume matching score (0–100)
- Matched skills
- Missing skills
- Matching reasoning
- Input and output token usage
- Estimated API cost
- Request ID for tracking

The application also supports batch resume analysis and provides friendly error responses when invalid input or AI service failures occur.

## 2. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.14 | Programming language |
| FastAPI | REST API framework |
| Uvicorn | ASGI server |
| Google Gemini API | AI resume analysis |
| Google GenAI SDK | Gemini integration |
| Pydantic | Structured response validation |
| PyMuPDF | PDF text extraction |
| tiktoken | Resume token estimation |
| python-dotenv | Environment variable management |
| HTTPX | HTTP timeout exception handling |
| pytest | Automated testing |
| httpx | API test client |

## 3. Project Structure

```text
Error Handling and Timeouts/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   │
│   ├── routes/
│   │   ├── __init__.py
│   │   └── analyze.py
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   └── analyzer.py
│   │
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── response.py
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
│
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 4. Features Implemented

### 4.1 Resume Input Handling

- Accepts PDF and TXT resume uploads.
- Accepts plain resume text.
- Accepts a job description.
- Extracts PDF content using PyMuPDF.
- Rejects empty resumes.
- Detects PDFs with no extractable text and returns an OCR-required message.
- Restricts uploaded files to 5 MB.
- Rejects unsupported file extensions.
- Enforces a configurable resume token limit.

### 4.2 AI Resume Analysis

Google Gemini compares the resume against the job description and generates structured JSON containing:

- Candidate name
- Matching score
- Matched skills
- Missing skills
- Reasoning

The analysis uses temperature 0 and a Pydantic response schema.

### 4.3 Error Handling

The application classifies failures into:

| Error | HTTP status | Friendly response |
|---|---:|---|
| Empty resume | 400 | Resume is empty |
| Invalid file type | 415 | Only PDF and TXT supported |
| File too large | 413 | Resume exceeds 5 MB |
| Resume token limit exceeded | 413 | Resume exceeds token limit |
| AI timeout | 503 | AI service timed out |
| Gemini rate limit | 503 | AI service is busy |
| Invalid AI JSON | 502 | AI service returned an invalid response |
| Unexpected AI failure | 502 | Unable to process resume |

### 4.4 Retry Mechanism

The application retries failed Gemini requests up to three times.

Retry configuration:

- Maximum attempts: 3
- Initial delay: 1 second
- Second delay: 2 seconds
- Backoff strategy: Exponential backoff
- Timeout: Configurable through environment variables

The retry mechanism handles:
- Timeout errors
- Rate-limit errors
- Invalid JSON responses

### 4.5 Token Usage and Cost Estimation

The API response includes:

- Input tokens
- Output tokens
- Thought tokens
- Total tokens
- Estimated API cost in USD

Cost estimation uses configurable input and output rates from `.env`.

The token counter uses `cl100k_base` as an approximate token estimator. Gemini's returned usage metadata is used for the actual response usage and cost calculation.

### 4.6 Batch Processing

The application provides a batch endpoint to analyze multiple resumes against one job description.

Features:
- Processes multiple uploaded resumes.
- Limits concurrent analysis using an asyncio semaphore.
- Reports successful and failed files separately.
- Returns individual analysis results.
- Provides a batch-level request ID.

### 4.7 Request Logging

- Generates a unique request ID.
- Logs request start and completion.
- Logs HTTP status codes.
- Logs LLM retry attempts and error categories.
- Avoids logging the Gemini API key.

## 5. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API welcome message |
| GET | `/health` | Health check |
| POST | `/analyze` | Analyze one resume |
| POST | `/analyze-batch` | Analyze multiple resumes |
| GET | `/docs` | Swagger API documentation |

### 5.1 Health Check

**GET `/health`**

Example response:

```json
{
  "status": "healthy",
  "service": "Resume Analyzer API"
}
```

### 5.2 Analyze a Single Resume

**POST `/analyze`**

Input:
- `file`: PDF or TXT resume (optional if resume text is supplied)
- `resume_text`: Plain resume text (optional if a file is supplied)
- `job_description`: Job description

Provide either a file or text, not both.

Example response:

```json
{
  "candidate_name": "Candidate Name",
  "score": 75,
  "matched_skills": [
    "Python",
    "FastAPI",
    "SQL"
  ],
  "missing_skills": [
    "REST API development"
  ],
  "reasoning": "The candidate matches several required skills.",
  "token_usage": {
    "input_tokens": 2055,
    "output_tokens": 167,
    "thought_tokens": 0,
    "total_tokens": 2222
  },
  "estimated_cost_usd": 0.0002723,
  "request_id": "generated-request-id"
}
```

Example values are illustrative.

### 5.3 Batch Resume Analysis

**POST `/analyze-batch`**

Input:
- `files`: Multiple PDF or TXT resumes
- `job_description`: Job description

Example response structure:

```json
{
  "request_id": "generated-request-id",
  "total_files": 2,
  "successful": 2,
  "failed": 0,
  "results": []
}
```

## 6. Environment Configuration

Create a `.env` file in the project root.

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite

LLM_TIMEOUT_SECONDS=30
MAX_RESUME_TOKENS=10000
MAX_RETRIES=3
MAX_BATCH_CONCURRENCY=3

GEMINI_INPUT_COST_PER_1M=0.10
GEMINI_OUTPUT_COST_PER_1M=0.40
```

**Security:** Never commit `.env` or expose the Gemini API key in source code, logs, screenshots, or GitHub.

The cost values are configurable assumptions and should be checked against the applicable Gemini model pricing.

## 7. Installation and Setup

### Step 1: Clone the repository

```bash
git clone https://github.com/kalyanasundar66/Week4-Day5-FirstHalf-Task-2-Error-Handling-and-Timeouts.git
```

### Step 2: Enter the project directory

```bash
cd Week4-Day5-FirstHalf-Task-2-Error-Handling-and-Timeouts
```

### Step 3: Create a virtual environment

```bash
python -m venv .venv
```

### Step 4: Activate the environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 5: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Configure environment variables

Create `.env` and configure the Gemini API key and application settings.

### Step 7: Start the application

```bash
python -m uvicorn app.main:app --reload
```

### Step 8: Open Swagger UI

```text
http://127.0.0.1:8000/docs
```

Health endpoint:

```text
http://127.0.0.1:8000/health
```

## 8. Testing and Verification

Run the automated tests:

```bash
python -m pytest -v
```

### Verified Test Results

| Test case | Result |
|---|---|
| Timeout error | PASSED |
| Rate-limit error | PASSED |
| Invalid JSON error | PASSED |
| Resume token limit | PASSED |
| Unsupported file | PASSED |
| Invalid JSON retry | PASSED |

**Latest test execution:**

```text
collected 6 items

tests/test_failures.py::test_timeout_error PASSED
tests/test_failures.py::test_rate_limit_error PASSED
tests/test_failures.py::test_invalid_json_error PASSED
tests/test_failures.py::test_resume_token_limit PASSED
tests/test_failures.py::test_unsupported_file PASSED
tests/test_retry.py::test_invalid_json_retry PASSED

========================
6 passed in 3.23s
========================
```

### Manual API Verification

The following were also tested:

- Successful single-resume analysis using Gemini.
- Unsupported JPG file rejection (415).
- Empty TXT resume rejection (400).
- 6 MB file rejection (413).
- Successful batch processing of two resumes.
- Request ID generation.
- Token usage and estimated cost reporting.
- Swagger UI and health endpoint.

### Simulated LLM Failure Verification

The retry mechanism was tested using mocked responses without making real Gemini requests.

| Scenario | Attempts | Final status |
|---|---:|---:|
| Rate limit | 3 | 503 |
| Timeout | 3 | 503 |
| Invalid JSON | 3 | 502 |

## 9. Limitations

- Resume token counting uses an approximate tokenizer rather than Gemini's native tokenizer.
- Cost estimates depend on the configured pricing assumptions.
- Scanned PDFs require OCR, which is not implemented in this API.
- AI-generated resume matching scores are estimates and should not be used as the sole basis for recruitment decisions.
- The batch endpoint uses a shared job description for the submitted resumes.

## 10. Future Improvements

- Add OCR support for scanned resumes.
- Add authentication and API access controls.
- Add structured monitoring and performance metrics.
- Add more automated tests for batch processing and mixed file uploads.
- Add persistent analysis history and database storage.
- Add per-file request identifiers for batch traceability.

## 11. Author

**Kalyana Sundar B**

GitHub: https://github.com/kalyanasundar66

## 12. Project Status

The application has passed the six automated tests reported above and the documented manual API checks.

Further integration and security checks should be completed before production deployment.