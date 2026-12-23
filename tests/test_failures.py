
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
        analyze_route,
        "analyze_resume",
        mock_analyzer
    )

    response = client.post(
        "/analyze",
        data={
            "resume_text": "Python developer",
            "job_description": JOB_DESCRIPTION
        }
    )

    assert response.status_code == 503


def test_rate_limit_error(monkeypatch):

    def mock_analyzer(*args):
        raise LLMServiceError(
            503,
            "The AI service is currently busy."
        )

    monkeypatch.setattr(
        analyze_route,
        "analyze_resume",
        mock_analyzer
    )

    response = client.post(
        "/analyze",
        data={
            "resume_text": "Python developer",
            "job_description": JOB_DESCRIPTION
        }
    )

    assert response.status_code == 503


def test_invalid_json_error(monkeypatch):

    def mock_analyzer(*args):
        raise LLMServiceError(
            502,
            "The AI service returned an invalid response."
        )

    monkeypatch.setattr(
        analyze_route,
        "analyze_resume",
        mock_analyzer
    )

    response = client.post(
        "/analyze",
        data={
            "resume_text": "Python developer",
            "job_description": JOB_DESCRIPTION
        }
    )

    assert response.status_code == 502


def test_resume_token_limit(monkeypatch):

    monkeypatch.setattr(
        analyze_route,
        "validate_resume_token_limit",
        lambda text: (_ for _ in ()).throw(
            ValueError("Resume exceeds token limit.")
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
