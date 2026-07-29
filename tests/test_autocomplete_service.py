"""Tests for AutocompleteService — typeahead suggestions."""

from __future__ import annotations

import json
from typing import Any

import pytest

from tecdoc_client.exceptions import TecdocAPIError, TecdocAuthError
from tecdoc_client.models.vehicle import AutoCompleteSuggestion
from tecdoc_client.services.autocomplete_service import (
    AsyncAutocompleteService,
    AutocompleteService,
)


@pytest.fixture
def autocomplete_svc_kwargs(
    base_service_kwargs: dict[str, Any],
) -> dict[str, Any]:
    """Default kwargs for constructing AutocompleteService / AsyncAutocompleteService."""
    return base_service_kwargs


# ---------------------------------------------------------------------------
# Sync: get_suggestions
# ---------------------------------------------------------------------------


class TestGetSuggestions:
    def test_returns_suggestions(
        self,
        httpx_mock: Any,
        autocomplete_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "suggestion": "Brake pad",
                            "suggestionType": "article",
                            "link": "https://example.com/brake-pad",
                        },
                        {
                            "suggestion": "Brake disc",
                            "suggestionType": "article",
                            "link": "https://example.com/brake-disc",
                        },
                    ]
                },
                "status": 200,
            },
        )

        svc = AutocompleteService(**autocomplete_svc_kwargs)
        result = svc.get_suggestions("Brake")

        assert len(result) == 2
        assert isinstance(result[0], AutoCompleteSuggestion)
        assert result[0].suggestion == "Brake pad"
        assert result[0].suggestion_type == "article"
        assert result[0].link == "https://example.com/brake-pad"
        assert isinstance(result[1], AutoCompleteSuggestion)
        assert result[1].suggestion == "Brake disc"
        assert result[1].link == "https://example.com/brake-disc"

    def test_sends_search_term_parameter(
        self,
        httpx_mock: Any,
        autocomplete_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = AutocompleteService(**autocomplete_svc_kwargs)
        svc.get_suggestions("Brake")

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getAutoCompleteSuggestions"]["searchTerm"] == "Brake"

    def test_with_optional_params(
        self,
        httpx_mock: Any,
        autocomplete_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = AutocompleteService(**autocomplete_svc_kwargs)
        svc.get_suggestions("Brake", lang="de", max_results=5)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getAutoCompleteSuggestions"]
        assert inner["searchTerm"] == "Brake"
        assert inner["lang"] == "de"
        assert inner["maxResults"] == 5

    def test_minimal_params_excludes_none(
        self,
        httpx_mock: Any,
        autocomplete_svc_kwargs: dict[str, Any],
    ) -> None:
        """Method-specific optional params should NOT appear when not passed.

        Base-service defaults (``provider``, ``lang``, ``articleCountry``,
        ``country``) are always injected by the transport layer — only
        method-level optional params are tested for absence here.
        """
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = AutocompleteService(**autocomplete_svc_kwargs)
        svc.get_suggestions("Brake")

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getAutoCompleteSuggestions"]
        assert "maxResults" not in inner

    def test_empty_response(
        self,
        httpx_mock: Any,
        autocomplete_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = AutocompleteService(**autocomplete_svc_kwargs)
        result = svc.get_suggestions("zzz")

        assert result == []

    def test_api_error_body_status(
        self,
        httpx_mock: Any,
        autocomplete_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            status_code=200,
            json={"status": 400, "statusText": "Bad request"},
        )

        svc = AutocompleteService(**autocomplete_svc_kwargs)

        with pytest.raises(TecdocAPIError, match="Bad request"):
            svc.get_suggestions("Brake")

    def test_auth_error(
        self,
        httpx_mock: Any,
        autocomplete_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        svc = AutocompleteService(**autocomplete_svc_kwargs)

        with pytest.raises(TecdocAuthError):
            svc.get_suggestions("Brake")


# ---------------------------------------------------------------------------
# Async: get_suggestions
# ---------------------------------------------------------------------------


class TestAsyncGetSuggestions:
    @pytest.mark.asyncio
    async def test_returns_suggestions(
        self,
        httpx_mock: Any,
        autocomplete_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "suggestion": "Brake pad",
                            "suggestionType": "article",
                            "link": "https://example.com/brake-pad",
                        },
                    ]
                },
                "status": 200,
            },
        )

        async with AsyncAutocompleteService(**autocomplete_svc_kwargs) as svc:
            result = await svc.get_suggestions("Brake")

        assert len(result) == 1
        assert isinstance(result[0], AutoCompleteSuggestion)
        assert result[0].suggestion == "Brake pad"
        assert result[0].suggestion_type == "article"

    @pytest.mark.asyncio
    async def test_sends_search_term_parameter(
        self,
        httpx_mock: Any,
        autocomplete_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        async with AsyncAutocompleteService(**autocomplete_svc_kwargs) as svc:
            await svc.get_suggestions("Oil")

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getAutoCompleteSuggestions"]["searchTerm"] == "Oil"

    @pytest.mark.asyncio
    async def test_empty_response(
        self,
        httpx_mock: Any,
        autocomplete_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        async with AsyncAutocompleteService(**autocomplete_svc_kwargs) as svc:
            result = await svc.get_suggestions("zzz")

        assert result == []

    @pytest.mark.asyncio
    async def test_auth_error(
        self,
        httpx_mock: Any,
        autocomplete_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        async with AsyncAutocompleteService(**autocomplete_svc_kwargs) as svc:
            with pytest.raises(TecdocAuthError):
                await svc.get_suggestions("Brake")
