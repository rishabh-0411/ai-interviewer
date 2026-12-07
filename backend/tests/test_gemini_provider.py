
from unittest.mock import Mock, patch

import pytest
from google.genai import errors

from app.ai.gemini_provider import GeminiProvider


@patch("app.ai.gemini_provider.genai.Client")
def test_generate_text_succeeds_without_retry(mock_client_class):
    mock_client = Mock()
    mock_client_class.return_value = mock_client

    mock_client.models.generate_content.return_value = Mock(
        text="Generated response"
    )

    provider = GeminiProvider()
    result = provider.generate_text("Test prompt")

    assert result == "Generated response"
    assert mock_client.models.generate_content.call_count == 1


@patch("app.ai.gemini_provider.genai.Client")
def test_generate_text_retries_after_server_error(mock_client_class):
    mock_client = Mock()
    mock_client_class.return_value = mock_client

    mock_client.models.generate_content.side_effect = [
        errors.ServerError(
            503,
            {"error": {"message": "Temporary server error"}}
        ),
        errors.ServerError(
            503,
            {"error": {"message": "Temporary server error"}}
        ),
        Mock(text="Generated response"),
    ]

    provider = GeminiProvider()
    result = provider.generate_text("Test prompt")

    assert result == "Generated response"
    assert mock_client.models.generate_content.call_count == 3


@patch("app.ai.gemini_provider.genai.Client")
def test_generate_text_raises_after_max_retries(mock_client_class):
    mock_client = Mock()
    mock_client_class.return_value = mock_client

    server_error = errors.ServerError(
        503,
        {"error": {"message": "Temporary server error"}}
    )

    mock_client.models.generate_content.side_effect = server_error

    provider = GeminiProvider()

    with pytest.raises(errors.ServerError):
        provider.generate_text("Test prompt")

    assert mock_client.models.generate_content.call_count == 3
