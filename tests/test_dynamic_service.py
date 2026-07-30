"""Tests for DynamicService — addDynamicAddress, addDynamicAPIKey."""

from __future__ import annotations

import json
from typing import Any

import pytest

from tecdoc_client.exceptions import TecdocAuthError
from tecdoc_client.services.dynamic_service import (
    AsyncDynamicService,
    DynamicService,
)


@pytest.fixture
def dynamic_svc_kwargs(base_service_kwargs: dict[str, Any]) -> dict[str, Any]:
    """Default kwargs for constructing DynamicService / AsyncDynamicService."""
    return base_service_kwargs


# ---------------------------------------------------------------------------
# Sync: add_dynamic_address
# ---------------------------------------------------------------------------


class TestAddDynamicAddress:
    def test_returns_response_dict(
        self,
        httpx_mock: Any,
        dynamic_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"addressId": 1, "status": "created"},
                    ],
                },
                "status": 200,
            },
        )

        svc = DynamicService(**dynamic_svc_kwargs)
        result = svc.add_dynamic_address(address="123 Main St")

        assert isinstance(result, list)
        assert result[0]["addressId"] == 1

    def test_sends_address_parameter(
        self,
        httpx_mock: Any,
        dynamic_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = DynamicService(**dynamic_svc_kwargs)
        svc.add_dynamic_address(address="123 Main St")

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["addDynamicAddress"]["address"] == "123 Main St"

    def test_with_all_optional_params(
        self,
        httpx_mock: Any,
        dynamic_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = DynamicService(**dynamic_svc_kwargs)
        svc.add_dynamic_address(
            address="456 Oak Ave",
            provider=10,
            country="DE",
            zip_code="10115",
            city="Berlin",
            name="Acme GmbH",
            phone="+49 30 123456",
            fax="+49 30 123457",
            email="info@acme.de",
            url="https://acme.de",
            contact_person="John Doe",
            is_active=True,
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["addDynamicAddress"]
        assert inner["address"] == "456 Oak Ave"
        assert inner["provider"] == 10
        assert inner["country"] == "DE"
        assert inner["zipCode"] == "10115"
        assert inner["city"] == "Berlin"
        assert inner["name"] == "Acme GmbH"
        assert inner["phone"] == "+49 30 123456"
        assert inner["fax"] == "+49 30 123457"
        assert inner["email"] == "info@acme.de"
        assert inner["url"] == "https://acme.de"
        assert inner["contactPerson"] == "John Doe"
        assert inner["isActive"] is True

    def test_auth_error(
        self,
        httpx_mock: Any,
        dynamic_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        svc = DynamicService(**dynamic_svc_kwargs)

        with pytest.raises(TecdocAuthError):
            svc.add_dynamic_address(address="test")


# ---------------------------------------------------------------------------
# Sync: add_dynamic_api_key
# ---------------------------------------------------------------------------


class TestAddDynamicApiKey:
    def test_returns_response_dict(
        self,
        httpx_mock: Any,
        dynamic_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"keyId": 1, "status": "created"},
                    ],
                },
                "status": 200,
            },
        )

        svc = DynamicService(**dynamic_svc_kwargs)
        result = svc.add_dynamic_api_key(api_key="new-api-key-123")

        assert isinstance(result, list)
        assert result[0]["keyId"] == 1

    def test_sends_api_key_parameter(
        self,
        httpx_mock: Any,
        dynamic_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = DynamicService(**dynamic_svc_kwargs)
        svc.add_dynamic_api_key(api_key="new-api-key-123")

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["addDynamicAPIKey"]["apiKey"] == "new-api-key-123"

    def test_with_optional_params(
        self,
        httpx_mock: Any,
        dynamic_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = DynamicService(**dynamic_svc_kwargs)
        svc.add_dynamic_api_key(
            api_key="new-key",
            description="Test key",
            is_active=True,
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["addDynamicAPIKey"]
        assert inner["apiKey"] == "new-key"
        assert inner["description"] == "Test key"
        assert inner["isActive"] is True

    def test_auth_error(
        self,
        httpx_mock: Any,
        dynamic_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        svc = DynamicService(**dynamic_svc_kwargs)

        with pytest.raises(TecdocAuthError):
            svc.add_dynamic_api_key(api_key="test")


# ---------------------------------------------------------------------------
# Async: add_dynamic_address
# ---------------------------------------------------------------------------


class TestAsyncAddDynamicAddress:
    @pytest.mark.asyncio
    async def test_returns_response_dict(
        self,
        httpx_mock: Any,
        dynamic_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"addressId": 1, "status": "created"},
                    ],
                },
                "status": 200,
            },
        )

        async with AsyncDynamicService(**dynamic_svc_kwargs) as svc:
            result = await svc.add_dynamic_address(address="123 Main St")

        assert isinstance(result, list)
        assert result[0]["addressId"] == 1

    @pytest.mark.asyncio
    async def test_auth_error(
        self,
        httpx_mock: Any,
        dynamic_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        async with AsyncDynamicService(**dynamic_svc_kwargs) as svc:
            with pytest.raises(TecdocAuthError):
                await svc.add_dynamic_address(address="test")


# ---------------------------------------------------------------------------
# Async: add_dynamic_api_key
# ---------------------------------------------------------------------------


class TestAsyncAddDynamicApiKey:
    @pytest.mark.asyncio
    async def test_returns_response_dict(
        self,
        httpx_mock: Any,
        dynamic_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"keyId": 1, "status": "created"},
                    ],
                },
                "status": 200,
            },
        )

        async with AsyncDynamicService(**dynamic_svc_kwargs) as svc:
            result = await svc.add_dynamic_api_key(api_key="new-api-key-123")

        assert isinstance(result, list)
        assert result[0]["keyId"] == 1

    @pytest.mark.asyncio
    async def test_auth_error(
        self,
        httpx_mock: Any,
        dynamic_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        async with AsyncDynamicService(**dynamic_svc_kwargs) as svc:
            with pytest.raises(TecdocAuthError):
                await svc.add_dynamic_api_key(api_key="test")
