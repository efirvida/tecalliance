"""Tests for HTTP transport, envelope normalization, and error handling."""

import json

import pytest

from tecdoc_client.exceptions import TecdocAPIError, TecdocAuthError
from tecdoc_client.services.base import AsyncBaseService, BaseService
from tecdoc_client.utils import build_array_param, normalize_response


class TestNormalizeResponse:
    """Unit tests for the envelope normalizer (no HTTP mocking needed)."""

    def test_pattern_a_extracts_data_array(self) -> None:
        response = {
            "data": {"array": [{"carId": 1}, {"carId": 2}]},
            "status": 200,
        }
        result = normalize_response(response)
        assert result == [{"carId": 1}, {"carId": 2}]

    def test_pattern_a_handles_empty_array(self) -> None:
        response = {"data": {"array": []}, "status": 200}
        result = normalize_response(response)
        assert result == []

    def test_pattern_b_finds_first_list_field(self) -> None:
        response = {
            "articles": [{"articleNumber": "ABC"}],
            "totalMatchingArticles": 1,
            "status": 200,
        }
        result = normalize_response(response)
        assert result == [{"articleNumber": "ABC"}]

    def test_pattern_b_picks_first_list_when_multiple(self) -> None:
        """Pattern B returns the first list-typed field found in iteration order."""
        response = {
            "linkageTargets": [{"id": 1}],
            "additionalData": [{"id": 2}],
            "status": 200,
        }
        result = normalize_response(response)
        assert result == [{"id": 1}]

    def test_pattern_a_takes_priority_over_pattern_b(self) -> None:
        """When data.array exists alongside another list field, data.array wins."""
        response = {
            "data": {"array": [{"priority": "A"}]},
            "otherList": [{"priority": "B"}],
            "status": 200,
        }
        result = normalize_response(response)
        assert result == [{"priority": "A"}]

    def test_unknown_format_raises_api_error(self) -> None:
        response = {"status": 200, "statusText": None}
        with pytest.raises(TecdocAPIError, match="Unrecognized response format"):
            normalize_response(response)

    def test_data_without_array_falls_back_to_pattern_b(self) -> None:
        """If data dict exists but has no array key, fall through to Pattern B."""
        response = {
            "data": {"count": 5},
            "items": [{"id": 1}],
            "status": 200,
        }
        result = normalize_response(response)
        assert result == [{"id": 1}]


class TestBuildArrayParam:
    def test_simple_list(self) -> None:
        assert build_array_param([1, 2, 3]) == {"array": [1, 2, 3]}

    def test_empty_list(self) -> None:
        assert build_array_param([]) == {"array": []}

    def test_single_element(self) -> None:
        assert build_array_param([42]) == {"array": [42]}

    def test_string_list(self) -> None:
        assert build_array_param(["a", "b"]) == {"array": ["a", "b"]}


class TestBaseServiceTransport:
    """Integration tests for the sync BaseService using httpx_mock."""

    def test_auth_header_sent_on_every_request(
        self, httpx_mock, base_service_kwargs
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": [{"id": 1}]}, "status": 200},
        )

        service = BaseService(**base_service_kwargs)
        result = service._request("getVersion")

        assert result == [{"id": 1}]
        request = httpx_mock.get_request()
        assert request.headers["X-API-Key"] == base_service_kwargs["api_key"]

    def test_request_body_contains_operation_name(
        self, httpx_mock, base_service_kwargs
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        service = BaseService(**base_service_kwargs)
        service._request("getManufacturers", {"manuId": 14})

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert "getManufacturers" in body
        assert body["getManufacturers"]["manuId"] == 14

    def test_401_raises_auth_error(
        self, httpx_mock, base_service_kwargs
    ) -> None:
        httpx_mock.add_response(
            status_code=401,
            json={"status": 401, "statusText": "Unauthorized"},
        )

        service = BaseService(**base_service_kwargs)

        with pytest.raises(TecdocAuthError, match="Authentication failed"):
            service._request("getVersion")

    def test_403_raises_auth_error_with_key_prefix(
        self, httpx_mock, base_service_kwargs
    ) -> None:
        httpx_mock.add_response(
            status_code=403,
            json={"status": 403, "statusText": "Forbidden"},
        )

        service = BaseService(**base_service_kwargs)

        with pytest.raises(TecdocAuthError, match="test-api"):
            service._request("getVersion")

    def test_500_raises_api_error_after_retries_exhausted(
        self, httpx_mock, base_service_kwargs
    ) -> None:
        httpx_mock.add_response(
            status_code=500,
            json={"status": 500, "statusText": "Internal Server Error"},
        )

        service = BaseService(**base_service_kwargs)

        with pytest.raises(TecdocAPIError, match="Server error after retries"):
            service._request("getVersion")

    def test_body_status_non_200_raises_api_error(
        self, httpx_mock, base_service_kwargs
    ) -> None:
        httpx_mock.add_response(
            status_code=200,
            json={"status": 400, "statusText": "Invalid provider"},
        )

        service = BaseService(**base_service_kwargs)

        with pytest.raises(TecdocAPIError, match="Invalid provider"):
            service._request("getManufacturers")

    def test_default_params_injected(
        self, httpx_mock, base_service_kwargs
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": [{"id": 1}]}, "status": 200},
        )

        kwargs = {**base_service_kwargs, "provider": 99, "lang": "de"}
        service = BaseService(**kwargs)
        service._request("getManufacturers", {"manuId": 14})

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getManufacturers"]
        assert inner["provider"] == 99
        assert inner["lang"] == "de"
        assert inner["manuId"] == 14
        assert "articleCountry" in inner  # default injected

    def test_caller_params_override_defaults(
        self, httpx_mock, base_service_kwargs
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        service = BaseService(**base_service_kwargs, lang="en")
        service._request("getManufacturers", {"lang": "fr"})

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        # Caller param wins over default
        assert body["getManufacturers"]["lang"] == "fr"

    def test_success_round_trip_pattern_a(
        self, httpx_mock, base_service_kwargs
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"manuId": 14, "manuName": "BMW"},
                        {"manuId": 25, "manuName": "Audi"},
                    ]
                },
                "status": 200,
            },
        )

        service = BaseService(**base_service_kwargs)
        result = service._request("getManufacturers")

        assert len(result) == 2
        assert result[0]["manuId"] == 14
        assert result[1]["manuName"] == "Audi"

    def test_success_round_trip_pattern_b(
        self, httpx_mock, base_service_kwargs
    ) -> None:
        httpx_mock.add_response(
            json={
                "articles": [
                    {"articleNumber": "ABC"},
                    {"articleNumber": "XYZ"},
                ],
                "totalMatchingArticles": 2,
                "status": 200,
            },
        )

        service = BaseService(**base_service_kwargs)
        result = service._request("getArticles")

        assert len(result) == 2
        assert result[0]["articleNumber"] == "ABC"

    def test_context_manager(
        self, httpx_mock, base_service_kwargs
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        with BaseService(**base_service_kwargs) as service:
            result = service._request("getVersion")

        assert result == []


class TestAsyncBaseServiceTransport:
    """Integration tests for the async BaseService using httpx_mock."""

    @pytest.mark.asyncio
    async def test_auth_header_sent_async(
        self, httpx_mock, base_service_kwargs
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": [{"id": 1}]}, "status": 200},
        )

        async with AsyncBaseService(**base_service_kwargs) as service:
            result = await service._request("getVersion")

        assert result == [{"id": 1}]
        request = httpx_mock.get_request()
        assert request.headers["X-API-Key"] == base_service_kwargs["api_key"]

    @pytest.mark.asyncio
    async def test_401_raises_auth_error_async(
        self, httpx_mock, base_service_kwargs
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        async with AsyncBaseService(**base_service_kwargs) as service:
            with pytest.raises(TecdocAuthError):
                await service._request("getVersion")

    @pytest.mark.asyncio
    async def test_body_status_non_200_async(
        self, httpx_mock, base_service_kwargs
    ) -> None:
        httpx_mock.add_response(
            status_code=200,
            json={"status": 400, "statusText": "Invalid parameter"},
        )

        async with AsyncBaseService(**base_service_kwargs) as service:
            with pytest.raises(TecdocAPIError, match="Invalid parameter"):
                await service._request("getManufacturers")

    @pytest.mark.asyncio
    async def test_default_params_async(
        self, httpx_mock, base_service_kwargs
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": [{"id": 1}]}, "status": 200},
        )

        async with AsyncBaseService(
            **base_service_kwargs, lang="fr"
        ) as service:
            await service._request("getManufacturers")

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getManufacturers"]["lang"] == "fr"

    @pytest.mark.asyncio
    async def test_500_raises_api_error_async(
        self, httpx_mock, base_service_kwargs
    ) -> None:
        httpx_mock.add_response(
            status_code=500,
            json={"status": 500, "statusText": "Server error"},
        )

        async with AsyncBaseService(**base_service_kwargs) as service:
            with pytest.raises(TecdocAPIError, match="Server error"):
                await service._request("getVersion")

    @pytest.mark.asyncio
    async def test_success_pattern_a_async(
        self, httpx_mock, base_service_kwargs
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {"array": [{"manuId": 14, "manuName": "BMW"}]},
                "status": 200,
            },
        )

        async with AsyncBaseService(**base_service_kwargs) as service:
            result = await service._request("getManufacturers")

        assert len(result) == 1
        assert result[0]["manuName"] == "BMW"
