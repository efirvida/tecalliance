"""Shared fixtures for tecdoc-client tests."""

import pytest

# pytest-httpx provides the `httpx_mock` fixture automatically.
# When max_retries=0, no custom transport is created, allowing httpx_mock to intercept requests.

ENDPOINT = "https://api.example.com/v3"
API_KEY = "test-api-key-12345678"


@pytest.fixture
def base_service_kwargs() -> dict:
    """Default kwargs for constructing BaseService / AsyncBaseService in tests."""
    return {
        "api_key": API_KEY,
        "endpoint_url": ENDPOINT,
        "max_retries": 0,  # Disable retry transport so httpx_mock can intercept
        "timeout": 5.0,
    }
