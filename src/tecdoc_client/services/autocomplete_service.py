"""Typeahead autocomplete suggestions service."""

from __future__ import annotations

from typing import Any

from tecdoc_client.models.vehicle import AutoCompleteSuggestion
from tecdoc_client.services.base import AsyncBaseService, BaseService


def _optional_str_param(
    params: dict[str, Any],
    key: str,
    value: str | None,
) -> None:
    """Set a camelCase key in *params* when *value* is not ``None``."""
    if value is not None:
        params[key] = value


def _optional_int_param(
    params: dict[str, Any],
    key: str,
    value: int | None,
) -> None:
    """Set a camelCase key in *params* when *value* is not ``None``."""
    if value is not None:
        params[key] = value


class AutocompleteService(BaseService):
    """Synchronous service for TecdocToCat typeahead autocomplete suggestions."""

    def get_suggestions(
        self,
        search_term: str,
        *,
        lang: str | None = None,
        max_results: int | None = None,
    ) -> list[AutoCompleteSuggestion]:
        """Get autocomplete suggestions for a search term.

        Args:
            search_term: The search text to get suggestions for.
            lang: Optional language override (e.g. ``"de"``).
            max_results: Optional maximum number of suggestions to return.

        Returns:
            List of :class:`AutoCompleteSuggestion` models.
            Returns an empty list when no suggestions match the term.
        """
        params: dict[str, Any] = {"searchTerm": search_term}
        _optional_str_param(params, "lang", lang)
        _optional_int_param(params, "maxResults", max_results)
        result = self._request("getAutoCompleteSuggestions", params)
        return self._map_results(result, AutoCompleteSuggestion)


class AsyncAutocompleteService(AsyncBaseService):
    """Asynchronous service for TecdocToCat typeahead autocomplete suggestions."""

    async def get_suggestions(
        self,
        search_term: str,
        *,
        lang: str | None = None,
        max_results: int | None = None,
    ) -> list[AutoCompleteSuggestion]:
        """Get autocomplete suggestions for a search term (async).

        Args:
            search_term: The search text to get suggestions for.
            lang: Optional language override (e.g. ``"de"``).
            max_results: Optional maximum number of suggestions to return.

        Returns:
            List of :class:`AutoCompleteSuggestion` models.
            Returns an empty list when no suggestions match the term.
        """
        params: dict[str, Any] = {"searchTerm": search_term}
        _optional_str_param(params, "lang", lang)
        _optional_int_param(params, "maxResults", max_results)
        result = await self._request("getAutoCompleteSuggestions", params)
        return self._map_results(result, AutoCompleteSuggestion)
