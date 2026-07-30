"""Tests for VinService — VIN-based vehicle data and OE parts lookup."""

from __future__ import annotations

import json
from typing import Any

import pytest

from tecdoc_client.enums import FavoredList
from tecdoc_client.exceptions import TecdocAPIError, TecdocAuthError
from tecdoc_client.models.vehicle import VinDetails, VinPart
from tecdoc_client.services.vin_service import (
    AsyncVinService,
    VinService,
)


@pytest.fixture
def vin_svc_kwargs(base_service_kwargs: dict[str, Any]) -> dict[str, Any]:
    """Default kwargs for constructing VinService / AsyncVinService."""
    return base_service_kwargs


# ---------------------------------------------------------------------------
# Sync: get_vehicle_data_by_vin
# ---------------------------------------------------------------------------


class TestGetVehicleDataByVin:
    VIN = "WBA3A5C52DF341644"

    def test_returns_vin_details(
        self,
        httpx_mock: Any,
        vin_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "carId": 12345,
                            "manuId": 14,
                            "manuName": "BMW",
                            "modelId": 623,
                            "modelName": "3 Series",
                            "typeNumber": "E92",
                            "yearOfConstruction": 2013,
                            "motorType": "N55B30",
                            "fuelTypeName": "Petrol",
                            "powerHp": 306,
                            "powerKw": 225,
                            "cylinderCapacity": 2979,
                            "vin": "WBA3A5C52DF341644",
                        },
                    ]
                },
                "status": 200,
            },
        )

        svc = VinService(**vin_svc_kwargs)
        result = svc.get_vehicle_data_by_vin(self.VIN)

        assert isinstance(result, VinDetails)
        assert result.car_id == 12345
        assert result.manu_name == "BMW"
        assert result.model_name == "3 Series"
        assert result.power_hp == 306
        assert result.vin == self.VIN

    def test_sends_vin_parameter(
        self,
        httpx_mock: Any,
        vin_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VinService(**vin_svc_kwargs)
        svc.get_vehicle_data_by_vin(self.VIN)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getVehicleDataByVINExt"]["vin"] == self.VIN

    def test_with_optional_filters(
        self,
        httpx_mock: Any,
        vin_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VinService(**vin_svc_kwargs)
        svc.get_vehicle_data_by_vin(
            self.VIN,
            favoured_list=FavoredList.FAVORED_ONLY,
            country="FR",
            country_group_flag=True,
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getVehicleDataByVINExt"]
        assert inner["vin"] == self.VIN
        assert inner["favouredList"] == 1
        assert inner["country"] == "FR"
        assert inner["countryGroupFlag"] is True

    def test_minimal_params_excludes_none(
        self,
        httpx_mock: Any,
        vin_svc_kwargs: dict[str, Any],
    ) -> None:
        """None optional params should NOT appear in the request body.

        Base-service defaults (``provider``, ``lang``, ``articleCountry``,
        ``country``) are always injected by the transport layer — only
        method-specific optional params are tested for absence here.
        """
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VinService(**vin_svc_kwargs)
        svc.get_vehicle_data_by_vin(self.VIN)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getVehicleDataByVINExt"]
        assert "favouredList" not in inner
        assert "countryGroupFlag" not in inner

    def test_empty_response_returns_empty_vin_details(
        self,
        httpx_mock: Any,
        vin_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VinService(**vin_svc_kwargs)
        result = svc.get_vehicle_data_by_vin(self.VIN)

        assert isinstance(result, VinDetails)
        assert result.car_id is None
        assert result.manu_name is None
        assert result.vin is None

    def test_api_error_body_status(
        self,
        httpx_mock: Any,
        vin_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            status_code=200,
            json={"status": 400, "statusText": "Invalid VIN"},
        )

        svc = VinService(**vin_svc_kwargs)

        with pytest.raises(TecdocAPIError, match="Invalid VIN"):
            svc.get_vehicle_data_by_vin(self.VIN)

    def test_auth_error(
        self,
        httpx_mock: Any,
        vin_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        svc = VinService(**vin_svc_kwargs)

        with pytest.raises(TecdocAuthError):
            svc.get_vehicle_data_by_vin(self.VIN)


# ---------------------------------------------------------------------------
# Sync: get_parts_by_vin
# ---------------------------------------------------------------------------


class TestGetPartsByVin:
    VIN = "WBA3A5C52DF341644"

    def test_returns_list_of_vin_parts(
        self,
        httpx_mock: Any,
        vin_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "articleId": 888,
                            "articleNumber": "11257563794",
                            "brandName": "BMW",
                            "brandNo": 10,
                            "genericArticleId": 1001,
                            "articleNormName": "Oil Filter",
                            "oeNumber": "11427563794",
                            "quantity": 1,
                            "usageType": "standard",
                        },
                        {
                            "articleId": 999,
                            "articleNumber": "13718507320",
                            "brandName": "BMW",
                            "brandNo": 10,
                            "genericArticleId": 2002,
                            "articleNormName": "Air Filter",
                            "oeNumber": "13718507320",
                            "quantity": 1,
                            "usageType": "standard",
                        },
                    ]
                },
                "status": 200,
            },
        )

        svc = VinService(**vin_svc_kwargs)
        result = svc.get_parts_by_vin(self.VIN)

        assert len(result) == 2
        assert isinstance(result[0], VinPart)
        assert result[0].article_id == 888
        assert result[0].article_number == "11257563794"
        assert result[0].oe_number == "11427563794"
        assert isinstance(result[1], VinPart)
        assert result[1].article_id == 999
        assert result[1].article_number == "13718507320"

    def test_sends_vin_parameter(
        self,
        httpx_mock: Any,
        vin_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VinService(**vin_svc_kwargs)
        svc.get_parts_by_vin(self.VIN)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getPartsByVINExt"]["vin"] == self.VIN

    def test_with_optional_filters(
        self,
        httpx_mock: Any,
        vin_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VinService(**vin_svc_kwargs)
        svc.get_parts_by_vin(
            self.VIN,
            favoured_list=FavoredList.FAVORED_ONLY,
            country="DE",
            country_group_flag=True,
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getPartsByVINExt"]
        assert inner["vin"] == self.VIN
        assert inner["favouredList"] == 1
        assert inner["country"] == "DE"
        assert inner["countryGroupFlag"] is True

    def test_empty_response(
        self,
        httpx_mock: Any,
        vin_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VinService(**vin_svc_kwargs)
        result = svc.get_parts_by_vin(self.VIN)

        assert result == []

    def test_auth_error(
        self,
        httpx_mock: Any,
        vin_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        svc = VinService(**vin_svc_kwargs)

        with pytest.raises(TecdocAuthError):
            svc.get_parts_by_vin(self.VIN)


# ---------------------------------------------------------------------------
# Async: get_vehicle_data_by_vin
# ---------------------------------------------------------------------------


class TestAsyncGetVehicleDataByVin:
    VIN = "WBA3A5C52DF341644"

    @pytest.mark.asyncio
    async def test_returns_vin_details(
        self,
        httpx_mock: Any,
        vin_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "carId": 12345,
                            "manuId": 14,
                            "manuName": "BMW",
                            "modelName": "3 Series",
                            "powerHp": 306,
                            "vin": self.VIN,
                        },
                    ]
                },
                "status": 200,
            },
        )

        async with AsyncVinService(**vin_svc_kwargs) as svc:
            result = await svc.get_vehicle_data_by_vin(self.VIN)

        assert isinstance(result, VinDetails)
        assert result.car_id == 12345
        assert result.manu_name == "BMW"
        assert result.vin == self.VIN

    @pytest.mark.asyncio
    async def test_empty_response(
        self,
        httpx_mock: Any,
        vin_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        async with AsyncVinService(**vin_svc_kwargs) as svc:
            result = await svc.get_vehicle_data_by_vin(self.VIN)

        assert isinstance(result, VinDetails)
        assert result.car_id is None
        assert result.manu_name is None

    @pytest.mark.asyncio
    async def test_auth_error(
        self,
        httpx_mock: Any,
        vin_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        async with AsyncVinService(**vin_svc_kwargs) as svc:
            with pytest.raises(TecdocAuthError):
                await svc.get_vehicle_data_by_vin(self.VIN)


# ---------------------------------------------------------------------------
# Async: get_parts_by_vin
# ---------------------------------------------------------------------------


class TestAsyncGetPartsByVin:
    VIN = "WBA3A5C52DF341644"

    @pytest.mark.asyncio
    async def test_returns_list_of_vin_parts(
        self,
        httpx_mock: Any,
        vin_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "articleId": 888,
                            "articleNumber": "11257563794",
                            "brandName": "BMW",
                            "genericArticleId": 1001,
                            "articleNormName": "Oil Filter",
                            "oeNumber": "11427563794",
                            "quantity": 1,
                        },
                    ]
                },
                "status": 200,
            },
        )

        async with AsyncVinService(**vin_svc_kwargs) as svc:
            result = await svc.get_parts_by_vin(self.VIN)

        assert len(result) == 1
        assert isinstance(result[0], VinPart)
        assert result[0].article_id == 888
        assert result[0].article_number == "11257563794"
        assert result[0].oe_number == "11427563794"

    @pytest.mark.asyncio
    async def test_empty_response(
        self,
        httpx_mock: Any,
        vin_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        async with AsyncVinService(**vin_svc_kwargs) as svc:
            result = await svc.get_parts_by_vin(self.VIN)

        assert result == []

    @pytest.mark.asyncio
    async def test_auth_error(
        self,
        httpx_mock: Any,
        vin_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        async with AsyncVinService(**vin_svc_kwargs) as svc:
            with pytest.raises(TecdocAuthError):
                await svc.get_parts_by_vin(self.VIN)
