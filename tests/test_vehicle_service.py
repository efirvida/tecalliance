"""Tests for VehicleService — linkage targets, criteria search, by IDs."""

from __future__ import annotations

import json
from typing import Any

import pytest

from tecdoc_client.enums import FavoredList, LinkageTargetType
from tecdoc_client.exceptions import TecdocAPIError, TecdocAuthError
from tecdoc_client.models.vehicle import (
    LinkageTargetDetails,
    LinkageTargetResult,
    VehicleSearchCriteria,
)
from tecdoc_client.services.vehicle_service import (
    AsyncVehicleService,
    VehicleService,
)


@pytest.fixture
def vehicle_svc_kwargs(base_service_kwargs: dict[str, Any]) -> dict[str, Any]:
    """Default kwargs for constructing VehicleService / AsyncVehicleService."""
    return base_service_kwargs


# ---------------------------------------------------------------------------
# Sync: get_linkage_targets
# ---------------------------------------------------------------------------


class TestGetLinkageTargets:
    def test_returns_list_of_linkage_targets(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "carId": 123,
                            "manuId": 14,
                            "manuName": "BMW",
                            "linkageTargetType": "P",
                            "powerHp": 200,
                            "fuelTypeName": "Diesel",
                        },
                        {
                            "carId": 456,
                            "manuId": 25,
                            "manuName": "Audi",
                            "linkageTargetType": "P",
                            "powerHp": 150,
                            "fuelTypeName": "Petrol",
                        },
                    ]
                },
                "status": 200,
            },
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        result = svc.get_linkage_targets()

        assert isinstance(result, LinkageTargetResult)
        assert len(result.items) == 2
        assert isinstance(result.items[0], LinkageTargetDetails)
        assert result.items[0].car_id == 123
        assert result.items[0].manu_name == "BMW"
        assert result.items[0].power_hp == 200
        assert result.items[1].car_id == 456

    def test_sends_default_linkage_target_type(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_linkage_targets()

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getLinkageTargets"]["linkageTargetType"] == "P"

    def test_with_axle_linkage_target_type(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_linkage_targets(linkage_target_type=LinkageTargetType.AXLE)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getLinkageTargets"]["linkageTargetType"] == "A"

    def test_with_motor_linkage_target_type(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_linkage_targets(linkage_target_type=LinkageTargetType.MOTOR)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getLinkageTargets"]["linkageTargetType"] == "M"

    def test_with_manufacturer_filter(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_linkage_targets(manu_id=14)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getLinkageTargets"]["manuId"] == 14

    def test_with_model_filter(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_linkage_targets(model_id=623)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getLinkageTargets"]["modelId"] == 623

    def test_with_car_id_filter(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_linkage_targets(car_id=123)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getLinkageTargets"]["carId"] == 123

    def test_with_linkage_target_id(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_linkage_targets(linkage_target_id=789)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getLinkageTargets"]["linkageTargetId"] == 789

    def test_with_favoured_list(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_linkage_targets(favoured_list=FavoredList.FAVORED_ONLY)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getLinkageTargets"]["favouredList"] == 1

    def test_with_country_override(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_linkage_targets(country="FR")

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getLinkageTargets"]["country"] == "FR"

    def test_with_country_group_flag(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_linkage_targets(country_group_flag=True)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getLinkageTargets"]["countryGroupFlag"] is True

    def test_empty_response(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        result = svc.get_linkage_targets()

        assert isinstance(result, LinkageTargetResult)
        assert result.items == []
        assert result.total_matching_articles is None
        assert result.max_allowed_page is None

    def test_auth_error(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        svc = VehicleService(**vehicle_svc_kwargs)

        with pytest.raises(TecdocAuthError):
            svc.get_linkage_targets()

    def test_api_error_body_status(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            status_code=200,
            json={"status": 400, "statusText": "Invalid parameter"},
        )

        svc = VehicleService(**vehicle_svc_kwargs)

        with pytest.raises(TecdocAPIError, match="Invalid parameter"):
            svc.get_linkage_targets()


# ---------------------------------------------------------------------------
# Sync: get_vehicle_ids_by_criteria
# ---------------------------------------------------------------------------


class TestGetVehicleIdsByCriteria:
    def test_returns_list_of_criteria_results(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "carId": 100,
                            "manuId": 14,
                            "manuName": "BMW",
                            "modelId": 623,
                            "modelDescription": "3 Series",
                            "powerHpFrom": 150,
                            "powerHpTo": 200,
                        },
                    ]
                },
                "status": 200,
            },
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        result = svc.get_vehicle_ids_by_criteria()

        assert len(result) == 1
        assert isinstance(result[0], VehicleSearchCriteria)
        assert result[0].car_id == 100
        assert result[0].model_description == "3 Series"

    def test_with_manufacturer_filter(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_vehicle_ids_by_criteria(manu_id=14)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getVehicleIdsByCriteria"]["manuId"] == 14

    def test_with_all_filters(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_vehicle_ids_by_criteria(
            manu_id=14,
            mod_id=623,
            model_description="3 Series",
            car_type=LinkageTargetType.PC,
            year_of_construction=2020,
            fuel_type_id=1,
            cylinder_capacity_from=1500,
            cylinder_capacity_to=3000,
            power_hp_from=150,
            power_hp_to=300,
            power_hp_type=True,
            favoured_list=FavoredList.FAVORED_ONLY,
            country_group_flag=True,
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getVehicleIdsByCriteria"]
        assert inner["manuId"] == 14
        assert inner["modId"] == 623
        assert inner["modelDescription"] == "3 Series"
        assert inner["carType"] == "P"
        assert inner["yearOfConstruction"] == 2020
        assert inner["fuelTypeId"] == 1
        assert inner["cylinderCapacityFrom"] == 1500
        assert inner["cylinderCapacityTo"] == 3000
        assert inner["powerHpFrom"] == 150
        assert inner["powerHpTo"] == 300
        assert inner["powerHpType"] is True
        assert inner["favouredList"] == 1
        assert inner["countryGroupFlag"] is True

    def test_minimal_params_excludes_none(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        """None params should NOT appear in the request body at all."""
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_vehicle_ids_by_criteria()

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getVehicleIdsByCriteria"]
        # Only default params (provider, lang, etc.) should be present
        assert "manuId" not in inner
        assert "fuelTypeId" not in inner

    def test_empty_response(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        result = svc.get_vehicle_ids_by_criteria()

        assert result == []

    def test_auth_error(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        svc = VehicleService(**vehicle_svc_kwargs)

        with pytest.raises(TecdocAuthError):
            svc.get_vehicle_ids_by_criteria()


# ---------------------------------------------------------------------------
# Sync: get_vehicle_by_ids
# ---------------------------------------------------------------------------


class TestGetVehicleByIds:
    def test_returns_list_of_vehicle_details(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "carId": 100,
                            "manuId": 14,
                            "manuName": "BMW",
                            "modelId": 623,
                            "modelName": "3 Series",
                            "powerHp": 200,
                            "fuelTypeName": "Diesel",
                        },
                    ]
                },
                "status": 200,
            },
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        result = svc.get_vehicle_by_ids([100])

        assert len(result) == 1
        assert isinstance(result[0], LinkageTargetDetails)
        assert result[0].car_id == 100
        assert result[0].manu_name == "BMW"

    def test_car_ids_wrapped_in_array(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_vehicle_by_ids([1, 2, 3])

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getVehicleByIds3"]
        assert inner["carIds"] == {"array": [1, 2, 3]}

    def test_single_car_id_wrapped(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_vehicle_by_ids([42])

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getVehicleByIds3"]
        assert inner["carIds"] == {"array": [42]}

    def test_with_linkage_target_type(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_vehicle_by_ids(
            [1], linkage_target_type=LinkageTargetType.CV,
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getVehicleByIds3"]
        assert inner["linkageTargetType"] == "O"

    def test_with_all_optional_params(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_vehicle_by_ids(
            [1, 2],
            favoured_list=FavoredList.FAVORED_ONLY,
            country="DE",
            countries_car_selection="DE",
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getVehicleByIds3"]
        assert inner["favouredList"] == 1
        assert inner["country"] == "DE"
        assert inner["countriesCarSelection"] == "DE"

    def test_empty_car_ids(self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any]) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        result = svc.get_vehicle_by_ids([])

        assert result == []

    def test_auth_error(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        svc = VehicleService(**vehicle_svc_kwargs)

        with pytest.raises(TecdocAuthError):
            svc.get_vehicle_by_ids([1])


# ---------------------------------------------------------------------------
# Async: get_linkage_targets
# ---------------------------------------------------------------------------


class TestAsyncGetLinkageTargets:
    @pytest.mark.asyncio
    async def test_returns_list_of_linkage_targets(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "carId": 123,
                            "manuId": 14,
                            "manuName": "BMW",
                            "powerHp": 200,
                        },
                    ]
                },
                "status": 200,
            },
        )

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            result = await svc.get_linkage_targets()

        assert isinstance(result, LinkageTargetResult)
        assert len(result.items) == 1
        assert isinstance(result.items[0], LinkageTargetDetails)
        assert result.items[0].car_id == 123
        assert result.items[0].manu_name == "BMW"

    @pytest.mark.asyncio
    async def test_empty_response(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            result = await svc.get_linkage_targets()

        assert isinstance(result, LinkageTargetResult)
        assert result.items == []
        assert result.total_matching_articles is None
        assert result.max_allowed_page is None

    @pytest.mark.asyncio
    async def test_auth_error(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            with pytest.raises(TecdocAuthError):
                await svc.get_linkage_targets()


# ---------------------------------------------------------------------------
# Async: get_vehicle_ids_by_criteria
# ---------------------------------------------------------------------------


class TestAsyncGetVehicleIdsByCriteria:
    @pytest.mark.asyncio
    async def test_returns_list_of_criteria_results(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "carId": 100,
                            "manuId": 14,
                            "modelId": 623,
                            "modelDescription": "3 Series",
                        },
                    ]
                },
                "status": 200,
            },
        )

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            result = await svc.get_vehicle_ids_by_criteria()

        assert len(result) == 1
        assert isinstance(result[0], VehicleSearchCriteria)
        assert result[0].car_id == 100

    @pytest.mark.asyncio
    async def test_empty_response(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            result = await svc.get_vehicle_ids_by_criteria()

        assert result == []

    @pytest.mark.asyncio
    async def test_auth_error(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            with pytest.raises(TecdocAuthError):
                await svc.get_vehicle_ids_by_criteria()


# ---------------------------------------------------------------------------
# Async: get_vehicle_by_ids
# ---------------------------------------------------------------------------


class TestAsyncGetVehicleByIds:
    @pytest.mark.asyncio
    async def test_returns_list_of_vehicle_details(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "carId": 100,
                            "manuId": 14,
                            "manuName": "BMW",
                            "modelName": "3 Series",
                        },
                    ]
                },
                "status": 200,
            },
        )

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            result = await svc.get_vehicle_by_ids([100])

        assert len(result) == 1
        assert isinstance(result[0], LinkageTargetDetails)
        assert result[0].car_id == 100

    @pytest.mark.asyncio
    async def test_car_ids_wrapped_in_array(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            await svc.get_vehicle_by_ids([1, 2, 3])

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getVehicleByIds3"]
        assert inner["carIds"] == {"array": [1, 2, 3]}

    @pytest.mark.asyncio
    async def test_empty_response(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            result = await svc.get_vehicle_by_ids([])

        assert result == []

    @pytest.mark.asyncio
    async def test_auth_error(
        self, httpx_mock: Any, vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            with pytest.raises(TecdocAuthError):
                await svc.get_vehicle_by_ids([1])
