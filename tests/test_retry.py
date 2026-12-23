
from unittest.mock import patch

from app.services.analyzer import (
    analyze_resume,
    LLMServiceError
)


class FakeResponse:
    text = "{ invalid json response"
    usage_metadata = None


def test_invalid_json_retry():

    with patch(
        "app.services.analyzer.client.models.generate_content",
        return_value=FakeResponse()
    ) as mock_gemini:

        with patch("app.services.analyzer.time.sleep"):

            try:
                analyze_resume(
                    "Sample resume",
                    "Python Developer"
                )

            except LLMServiceError as error:

                print("Final HTTP status:", error.status_code)
                print("Friendly message:", error.message)
                print("Gemini attempts:", mock_gemini.call_count)


if __name__ == "__main__":
    test_invalid_json_retry()
