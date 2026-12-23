from fastapi.testclient import TestClient
from unittest.mock import patch

from app.main import app
from app.routes.analyze import LLMServiceError

client = TestClient(app)

tests = [
    (
        "Timeout",
        503,
        "The AI service timed out. Please try again.",
    ),
    (
        "Rate limit",
        503,
        "The AI service is currently busy. Please try again later.",
    ),
    (
        "Invalid JSON",
        502,
        "The AI service returned an invalid response. Please retry your request.",
    ),
]

for name, status_code, message in tests:
    error = LLMServiceError(status_code, message)

    with patch(
        "app.routes.analyze.analyze_resume",
        side_effect=error,
    ):
        response = client.post(
            "/analyze",
            data={
                "job_description": "Python Developer",
                "resume_text": "Python developer with Python and SQL experience.",
            },
        )

    print(f"\nTest: {name}")
    print("HTTP status:", response.status_code)
    print("Response:", response.json())
    print("Request ID:", response.headers.get("X-Request-ID"))

    assert response.status_code == status_code
    assert response.json()["detail"] == message
    assert response.headers.get("X-Request-ID")

print("\nAll three manual failure checks passed.")
