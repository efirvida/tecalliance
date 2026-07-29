"""Exception hierarchy for tecdoc-client."""


class TecdocError(Exception):
    """Base exception for all tecdoc-client errors."""


class TecdocAuthError(TecdocError):
    """Raised on HTTP 401/403 responses (invalid or expired API key)."""


class TecdocAPIError(TecdocError):
    """Raised on non-2xx API responses or when the response body status is not 200."""


class TecdocValidationError(TecdocError):
    """Raised when a Pydantic model fails to validate a response.

    The original pydantic.ValidationError is accessible via __cause__.
    """


class TecdocTimeoutError(TecdocError):
    """Raised when a request exceeds the configured timeout."""


class TecdocConnectionError(TecdocError):
    """Raised when a connection to the API endpoint fails."""
