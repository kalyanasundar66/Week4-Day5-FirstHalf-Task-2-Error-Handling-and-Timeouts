
from fastapi.testclient import TestClient

import app.routes.analyze as analyze_route

from app.main import app
from app.services.analyzer import LLMServiceError


client = TestClient(app)

JOB_DESCRIPTION = "Python Developer with SQL skills."


def test_timeout_error(monkeypatch):
    def mock_analyzer(*args):
        raise LLMServiceError(
            503,
            "The AI service timed out. Please try again."
        )

    monkeypatch.setattr(
        analyze_route, "analyze_resume", mock_analyzer
    )

    response = client.post(
        "/analyze",
        data={
            "resume_text": "Python developer",
            "job_description": JOB_DESCRIPTION
        }
    )

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "The AI service timed out. Please try again."
    )


def test_rate_limit_error(monkeypatch):
    def mock_analyzer(*args):
        raise LLMServiceError(
            503,
            "The AI service is currently busy. "
            "Please try again later."
        )

    monkeypatch.setattr(
        analyze_route, "analyze_resume", mock_analyzer
    )

    response = client.post(
        "/analyze",
        data={
            "resume_text": "Python developer",
            "job_description": JOB_DESCRIPTION
        }
    )

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "The AI service is currently busy. "
        "Please try again later."
    )


def test_invalid_json_error(monkeypatch):
    def mock_analyzer(*args):
        raise LLMServiceError(
            502,
            "The AI service returned an invalid response. "
            "Please retry your request."
        )

    monkeypatch.setattr(
        analyze_route, "analyze_resume", mock_analyzer
    )

    response = client.post(
        "/analyze",
        data={
            "resume_text": "Python developer",
            "job_description": JOB_DESCRIPTION
        }
    )

    assert response.status_code == 502
    assert response.json()["detail"] == (
        "The AI service returned an invalid response. "
        "Please retry your request."
    )


def test_resume_token_limit(monkeypatch):
    monkeypatch.setattr(
        analyze_route,
        "validate_resume_token_limit",
        lambda text: (_ for _ in ()).throw(
            ValueError(
                "Resume exceeds the maximum limit of "
                "10000 tokens. Received 10500 tokens."
            )
        )
    )

    response = client.post(
        "/analyze",
        data={
            "resume_text": "A" * 1000,
            "job_description": JOB_DESCRIPTION
        }
    )

    assert response.status_code == 413
    assert response.json()["detail"] == (
        "Resume exceeds the maximum limit of "
        "10000 tokens. Received 10500 tokens."
    )


def test_unsupported_file():
    response = client.post(
        "/analyze",
        files={
            "file": (
                "resume.docx",
                b"sample resume",
                "application/octet-stream"
            )
        },
        data={
            "job_description": JOB_DESCRIPTION
        }
    )

    assert response.status_code == 415
    assert response.json()["detail"] == (
        "Only PDF and TXT resume files are supported."
    )
