
from unittest.mock import patch

import pytest

from app.services.analyzer import (
    analyze_resume,
    LLMServiceError,
)


class FakeResponse:
    text = "{ invalid json response"
    usage_metadata = None


def test_invalid_json_retry():

    with patch(
        "app.services.analyzer.client.models.generate_content",
        return_value=FakeResponse()
    ) as mock_gemini:

        with patch("app.services.analyzer.time.sleep") as mock_sleep:

            with pytest.raises(LLMServiceError) as exc_info:
                analyze_resume(
                    "Sample resume",
                    "Python Developer"
                )

    assert exc_info.value.status_code == 502
    assert "invalid response" in exc_info.value.message.lower()
    assert mock_gemini.call_count == 3
    assert mock_sleep.call_count == 2
