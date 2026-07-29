"""Python client for Tecalliance TecdocToCat Pegasus 3.0 JSON API."""

from tecdoc_client.client import AsyncTecdocClient, TecdocClient
from tecdoc_client.exceptions import (
    TecdocAPIError,
    TecdocAuthError,
    TecdocConnectionError,
    TecdocError,
    TecdocTimeoutError,
    TecdocValidationError,
)

__version__ = "0.1.0"

__all__ = [
    "AsyncTecdocClient",
    "TecdocAPIError",
    "TecdocAuthError",
    "TecdocClient",
    "TecdocConnectionError",
    "TecdocError",
    "TecdocTimeoutError",
    "TecdocValidationError",
    "__version__",
]
