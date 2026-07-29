"""Base HTTP service with transport, auth, retry, and envelope normalization."""

from __future__ import annotations

from typing import Any, Self

import httpx
from pydantic import ValidationError as PydanticValidationError

from tecdoc_client.enums import ARTICLE_COUNTRY, COUNTRY, LANG, PROVIDER
from tecdoc_client.exceptions import (
    TecdocAPIError,
    TecdocAuthError,
    TecdocConnectionError,
    TecdocTimeoutError,
    TecdocValidationError,
)
from tecdoc_client.utils import normalize_response

_HTTP_STATUS_OK = 200
_HTTP_STATUS_UNAUTHORIZED = 401
_HTTP_STATUS_FORBIDDEN = 403
_HTTP_STATUS_BAD_REQUEST = 400
_HTTP_STATUS_SERVER_ERROR = 500

_AUTH_ERROR_STATUSES = (_HTTP_STATUS_UNAUTHORIZED, _HTTP_STATUS_FORBIDDEN)
_KEY_PREFIX_LENGTH = 8


def _handle_body_status(data: dict[str, Any], method_name: str) -> None:
    """Check the body-level status field and raise on non-200.

    The TecdocToCat API always returns HTTP 200 and signals errors
    via the body's ``status`` field:

    - ``401`` / ``403`` → :class:`TecdocAuthError`
    - Other non-200   → :class:`TecdocAPIError`

    Args:
        data: Parsed JSON response body.
        method_name: The API operation name (for error context).

    Raises:
        TecdocAuthError: On body-level 401/403.
        TecdocAPIError: On other non-200 body status.
    """
    body_status = data.get("status")
    if body_status is None or body_status == _HTTP_STATUS_OK:
        return

    status_text = data.get("statusText", "") or data.get("error", "")

    # Body-level 401/403 → auth error (these are the common case)
    if body_status in _AUTH_ERROR_STATUSES:
        raise TecdocAuthError(
            f"Authentication failed for '{method_name}': {status_text}"
            if status_text
            else f"Authentication failed for '{method_name}' (status {body_status})",
        )

    # Other non-200 → general API error
    raise TecdocAPIError(
        f"'{method_name}' returned status {body_status}"
        + (f": {status_text}" if status_text else ""),
    )


class BaseService:
    """Synchronous HTTP transport with X-API-Key auth, retry, and envelope normalization.

    All domain services inherit from this to share transport configuration.
    """

    def __init__(
        self,
        api_key: str,
        endpoint_url: str,
        provider: int = PROVIDER,
        lang: str = LANG,
        article_country: str = ARTICLE_COUNTRY,
        country: str = COUNTRY,
        timeout: float = 30.0,
        max_retries: int = 3,
    ) -> None:
        self.api_key = api_key
        self.endpoint_url = endpoint_url.rstrip("/")
        self.provider = provider
        self.lang = lang
        self.article_country = article_country
        self.country = country
        self.timeout = timeout
        self.max_retries = max_retries

        transport = (
            httpx.HTTPTransport(retries=max_retries) if max_retries > 0 else None
        )
        self._client = httpx.Client(
            headers={"X-API-Key": api_key},
            timeout=httpx.Timeout(timeout),
            transport=transport,
        )

    def _default_params(self) -> dict[str, Any]:
        """Return the default parameters injected into every API request."""
        return {
            "provider": self.provider,
            "lang": self.lang,
            "articleCountry": self.article_country,
            "country": self.country,
        }

    def _build_params(self, base: dict[str, Any] | None = None) -> dict[str, Any]:
        """Merge constructor defaults with caller-provided params.

        Args:
            base: Operation-specific parameters.

        Returns:
            Merged dict with defaults applied and caller params taking precedence.
        """
        params: dict[str, Any] = {**self._default_params()}
        if base:
            params.update(base)
        return params

    def _request(
        self, method_name: str, params: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """Send a POST request to the API and normalize the response.

        Args:
            method_name: The API operation name (top-level JSON key).
            params: Operation-specific parameters.

        Returns:
            List of dicts extracted from the normalized response envelope.

        Raises:
            TecdocAuthError: On HTTP 401/403.
            TecdocAPIError: On non-200 body status or 5xx after retries exhausted.
            TecdocTimeoutError: On request timeout.
            TecdocConnectionError: On connection failure.
        """
        body = {method_name: self._build_params(params or {})}

        try:
            response = self._client.post(self.endpoint_url, json=body)
        except httpx.TimeoutException as exc:
            raise TecdocTimeoutError(
                f"Request timed out after {self.timeout}s",
            ) from exc
        except httpx.ConnectError as exc:
            raise TecdocConnectionError(
                f"Failed to connect to {self.endpoint_url}",
            ) from exc
        except httpx.HTTPError as exc:
            raise TecdocAPIError(f"HTTP transport error: {exc}") from exc

        # Authentication errors — check before body parsing
        if response.status_code in _AUTH_ERROR_STATUSES:
            key_prefix = (
                self.api_key[:_KEY_PREFIX_LENGTH]
                if len(self.api_key) >= _KEY_PREFIX_LENGTH
                else self.api_key
            )
            raise TecdocAuthError(
                f"Authentication failed (HTTP {response.status_code}). "
                f"Key prefix: {key_prefix}...",
            )

        # 5xx after retries exhausted
        if response.status_code >= _HTTP_STATUS_SERVER_ERROR:
            raise TecdocAPIError(
                f"Server error after retries exhausted: HTTP {response.status_code}",
            )

        # Parse JSON body
        try:
            data: dict[str, Any] = response.json()
        except Exception as exc:
            raise TecdocAPIError(
                f"Failed to parse JSON response (HTTP {response.status_code})",
            ) from exc

        # Check body-level status (API always returns HTTP 200)
        _handle_body_status(data, method_name)

        # Handle unexpected 4xx that made it through
        if response.status_code >= _HTTP_STATUS_BAD_REQUEST:
            raise TecdocAPIError(
                f"HTTP {response.status_code} for '{method_name}': {response.text[:500]}",
            )

        return normalize_response(data)

    def _request_raw(
        self, method_name: str, params: dict[str, Any] | None = None,
    ) -> tuple[list[dict[str, Any]], dict[str, Any]]:
        """Send a POST request and return both normalized data and raw response.

        Like ``_request`` but also returns the full response dict so callers
        can extract metadata fields (pagination totals, etc.).

        Args:
            method_name: The API operation name (top-level JSON key).
            params: Operation-specific parameters.

        Returns:
            Tuple of (normalized_data, raw_response_dict).
        """
        body = {method_name: self._build_params(params or {})}

        try:
            response = self._client.post(self.endpoint_url, json=body)
        except httpx.TimeoutException as exc:
            raise TecdocTimeoutError(
                f"Request timed out after {self.timeout}s",
            ) from exc
        except httpx.ConnectError as exc:
            raise TecdocConnectionError(
                f"Failed to connect to {self.endpoint_url}",
            ) from exc
        except httpx.HTTPError as exc:
            raise TecdocAPIError(f"HTTP transport error: {exc}") from exc

        if response.status_code in _AUTH_ERROR_STATUSES:
            key_prefix = (
                self.api_key[:_KEY_PREFIX_LENGTH]
                if len(self.api_key) >= _KEY_PREFIX_LENGTH
                else self.api_key
            )
            raise TecdocAuthError(
                f"Authentication failed (HTTP {response.status_code}). "
                f"Key prefix: {key_prefix}...",
            )

        if response.status_code >= _HTTP_STATUS_SERVER_ERROR:
            raise TecdocAPIError(
                f"Server error after retries exhausted: HTTP {response.status_code}",
            )

        try:
            data: dict[str, Any] = response.json()
        except Exception as exc:
            raise TecdocAPIError(
                f"Failed to parse JSON response (HTTP {response.status_code})",
            ) from exc

        _handle_body_status(data, method_name)

        if response.status_code >= _HTTP_STATUS_BAD_REQUEST:
            raise TecdocAPIError(
                f"HTTP {response.status_code} for '{method_name}': {response.text[:500]}",
            )

        return normalize_response(data), data

    def _map_results(
        self, result: list[dict[str, Any]], model_cls: type,
    ) -> list[Any]:
        """Parse a list of dicts into a list of Pydantic model instances.

        Args:
            result: Normalized list of dicts from ``_request``.
            model_cls: Pydantic model class to instantiate each dict into.

        Returns:
            List of model instances.

        Raises:
            TecdocValidationError: On Pydantic validation failure.
        """
        try:
            return [model_cls(**item) for item in result]
        except PydanticValidationError as exc:
            raise TecdocValidationError(
                f"Failed to parse {model_cls.__name__}: {exc}",
            ) from exc

    def close(self) -> None:
        """Close the underlying HTTP client."""
        self._client.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()


class AsyncBaseService:
    """Asynchronous HTTP transport with X-API-Key auth, retry, and envelope normalization.

    All async domain services inherit from this to share transport configuration.
    """

    def __init__(
        self,
        api_key: str,
        endpoint_url: str,
        provider: int = PROVIDER,
        lang: str = LANG,
        article_country: str = ARTICLE_COUNTRY,
        country: str = COUNTRY,
        timeout: float = 30.0,
        max_retries: int = 3,
    ) -> None:
        self.api_key = api_key
        self.endpoint_url = endpoint_url.rstrip("/")
        self.provider = provider
        self.lang = lang
        self.article_country = article_country
        self.country = country
        self.timeout = timeout
        self.max_retries = max_retries

        transport = (
            httpx.AsyncHTTPTransport(retries=max_retries)
            if max_retries > 0
            else None
        )
        self._client = httpx.AsyncClient(
            headers={"X-API-Key": api_key},
            timeout=httpx.Timeout(timeout),
            transport=transport,
        )

    def _default_params(self) -> dict[str, Any]:
        """Return the default parameters injected into every API request."""
        return {
            "provider": self.provider,
            "lang": self.lang,
            "articleCountry": self.article_country,
            "country": self.country,
        }

    def _build_params(self, base: dict[str, Any] | None = None) -> dict[str, Any]:
        """Merge constructor defaults with caller-provided params."""
        params: dict[str, Any] = {**self._default_params()}
        if base:
            params.update(base)
        return params

    async def _request(
        self, method_name: str, params: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """Send an async POST request to the API and normalize the response.

        Args:
            method_name: The API operation name (top-level JSON key).
            params: Operation-specific parameters.

        Returns:
            List of dicts extracted from the normalized response envelope.

        Raises:
            TecdocAuthError: On HTTP 401/403.
            TecdocAPIError: On non-200 body status or 5xx after retries exhausted.
            TecdocTimeoutError: On request timeout.
            TecdocConnectionError: On connection failure.
        """
        body = {method_name: self._build_params(params or {})}

        try:
            response = await self._client.post(self.endpoint_url, json=body)
        except httpx.TimeoutException as exc:
            raise TecdocTimeoutError(
                f"Request timed out after {self.timeout}s",
            ) from exc
        except httpx.ConnectError as exc:
            raise TecdocConnectionError(
                f"Failed to connect to {self.endpoint_url}",
            ) from exc
        except httpx.HTTPError as exc:
            raise TecdocAPIError(f"HTTP transport error: {exc}") from exc

        if response.status_code in _AUTH_ERROR_STATUSES:
            key_prefix = (
                self.api_key[:_KEY_PREFIX_LENGTH]
                if len(self.api_key) >= _KEY_PREFIX_LENGTH
                else self.api_key
            )
            raise TecdocAuthError(
                f"Authentication failed (HTTP {response.status_code}). "
                f"Key prefix: {key_prefix}...",
            )

        if response.status_code >= _HTTP_STATUS_SERVER_ERROR:
            raise TecdocAPIError(
                f"Server error after retries exhausted: HTTP {response.status_code}",
            )

        try:
            data: dict[str, Any] = response.json()
        except Exception as exc:
            raise TecdocAPIError(
                f"Failed to parse JSON response (HTTP {response.status_code})",
            ) from exc

        _handle_body_status(data, method_name)

        if response.status_code >= _HTTP_STATUS_BAD_REQUEST:
            raise TecdocAPIError(
                f"HTTP {response.status_code} for '{method_name}': {response.text[:500]}",
            )

        return normalize_response(data)

    async def _request_raw(
        self, method_name: str, params: dict[str, Any] | None = None,
    ) -> tuple[list[dict[str, Any]], dict[str, Any]]:
        """Send an async POST request and return both normalized data and raw response.

        Like ``_request`` but also returns the full response dict so callers
        can extract metadata fields (pagination totals, etc.).
        """
        body = {method_name: self._build_params(params or {})}

        try:
            response = await self._client.post(self.endpoint_url, json=body)
        except httpx.TimeoutException as exc:
            raise TecdocTimeoutError(
                f"Request timed out after {self.timeout}s",
            ) from exc
        except httpx.ConnectError as exc:
            raise TecdocConnectionError(
                f"Failed to connect to {self.endpoint_url}",
            ) from exc
        except httpx.HTTPError as exc:
            raise TecdocAPIError(f"HTTP transport error: {exc}") from exc

        if response.status_code in _AUTH_ERROR_STATUSES:
            key_prefix = (
                self.api_key[:_KEY_PREFIX_LENGTH]
                if len(self.api_key) >= _KEY_PREFIX_LENGTH
                else self.api_key
            )
            raise TecdocAuthError(
                f"Authentication failed (HTTP {response.status_code}). "
                f"Key prefix: {key_prefix}...",
            )

        if response.status_code >= _HTTP_STATUS_SERVER_ERROR:
            raise TecdocAPIError(
                f"Server error after retries exhausted: HTTP {response.status_code}",
            )

        try:
            data: dict[str, Any] = response.json()
        except Exception as exc:
            raise TecdocAPIError(
                f"Failed to parse JSON response (HTTP {response.status_code})",
            ) from exc

        _handle_body_status(data, method_name)

        if response.status_code >= _HTTP_STATUS_BAD_REQUEST:
            raise TecdocAPIError(
                f"HTTP {response.status_code} for '{method_name}': {response.text[:500]}",
            )

        return normalize_response(data), data

    def _map_results(
        self, result: list[dict[str, Any]], model_cls: type,
    ) -> list[Any]:
        """Parse a list of dicts into a list of Pydantic model instances.

        Args:
            result: Normalized list of dicts from ``_request``.
            model_cls: Pydantic model class to instantiate each dict into.

        Returns:
            List of model instances.

        Raises:
            TecdocValidationError: On Pydantic validation failure.
        """
        try:
            return [model_cls(**item) for item in result]
        except PydanticValidationError as exc:
            raise TecdocValidationError(
                f"Failed to parse {model_cls.__name__}: {exc}",
            ) from exc

    async def aclose(self) -> None:
        """Close the underlying async HTTP client."""
        await self._client.aclose()

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(self, *args: object) -> None:
        await self.aclose()
