"""Tests for MotorService — motor by IDs, criteria search, car-type term search."""

from __future__ import annotations

import json
from typing import Any, ClassVar

import pytest

from tecdoc_client.enums import FavoredList, LinkageTargetType
from tecdoc_client.exceptions import TecdocAuthError
from tecdoc_client.models.vehicle import MotorCriteria, MotorDetails
from tecdoc_client.services.motor_service import (
    AsyncMotorService,
    MotorService,
)

# ---------------------------------------------------------------------------
# Sync: get_motor_by_ids
# ---------------------------------------------------------------------------


class TestGetMotorByIds:
    MOTOR_IDS: ClassVar[list[int]] = [5001, 5002]

    def test_returns_motor_details_list(
        self,
        httpx_mock: Any,
        motor_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "motorId": 5001,
                            "motorCode": "N55B30",
                            "motorDescription": "3.0L Turbo I6",
                            "fuelTypeId": 1,
                            "fuelTypeName": "Petrol",
                            "cylinderCapacity": 2979,
                            "powerHp": 306,
                            "powerKw": 225,
                            "yearOfConstruction": 2010,
                            "manuId": 14,
                            "manuName": "BMW",
                            "sortNumber": 1,
                        },
                        {
                            "motorId": 5002,
                            "motorCode": "N20B20",
                            "motorDescription": "2.0L Turbo I4",
                            "fuelTypeId": 1,
                            "fuelTypeName": "Petrol",
                            "cylinderCapacity": 1997,
                            "powerHp": 184,
                            "powerKw": 135,
                            "manuId": 14,
                            "manuName": "BMW",
                            "sortNumber": 2,
                        },
                    ],
                },
                "status": 200,
            },
        )

        svc = MotorService(**motor_svc_kwargs)
        result = svc.get_motor_by_ids(self.MOTOR_IDS)

        assert len(result) == 2
        assert isinstance(result[0], MotorDetails)
        assert result[0].motor_id == 5001
        assert result[0].motor_code == "N55B30"
        assert result[0].power_hp == 306
        assert result[1].motor_id == 5002
        assert result[1].motor_code == "N20B20"

    def test_wraps_ids_in_array_param(
        self,
        httpx_mock: Any,
        motor_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = MotorService(**motor_svc_kwargs)
        svc.get_motor_by_ids(self.MOTOR_IDS)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getMotorByIds2"]
        assert inner["motorIds"] == {"array": [5001, 5002]}
        assert inner["linkageTargetType"] == "M"

    def test_with_optional_filters(
        self,
        httpx_mock: Any,
        motor_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = MotorService(**motor_svc_kwargs)
        svc.get_motor_by_ids(
            self.MOTOR_IDS,
            favoured_list=FavoredList.FAVORED_ONLY,
            country="DE",
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getMotorByIds2"]
        assert inner["favouredList"] == 1
        assert inner["country"] == "DE"

    def test_empty_response(
        self,
        httpx_mock: Any,
        motor_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = MotorService(**motor_svc_kwargs)
        result = svc.get_motor_by_ids(self.MOTOR_IDS)

        assert result == []

    def test_auth_error(
        self,
        httpx_mock: Any,
        motor_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        svc = MotorService(**motor_svc_kwargs)

        with pytest.raises(TecdocAuthError):
            svc.get_motor_by_ids(self.MOTOR_IDS)


# ---------------------------------------------------------------------------
# Sync: get_motor_ids_by_manu_criteria
# ---------------------------------------------------------------------------


class TestGetMotorIdsByManuCriteria:
    MANU_ID = 14

    def test_returns_motor_criteria_list(
        self,
        httpx_mock: Any,
        motor_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "motorId": 5001,
                            "manuId": 14,
                            "manuName": "BMW",
                            "modelId": 623,
                            "modelName": "3 Series",
                            "fuelTypeId": 1,
                            "fuelTypeName": "Petrol",
                            "cylinderCapacityFrom": 2979,
                            "cylinderCapacityTo": 2979,
                            "powerHpFrom": 306,
                            "powerHpTo": 306,
                            "motorCode": "N55B30",
                            "yearOfConstruction": 2010,
                        },
                    ],
                },
                "status": 200,
            },
        )

        svc = MotorService(**motor_svc_kwargs)
        result = svc.get_motor_ids_by_manu_criteria(self.MANU_ID)

        assert len(result) == 1
        assert isinstance(result[0], MotorCriteria)
        assert result[0].motor_id == 5001
        assert result[0].manu_name == "BMW"
        assert result[0].power_hp_from == 306

    def test_sends_required_manu_id(
        self,
        httpx_mock: Any,
        motor_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = MotorService(**motor_svc_kwargs)
        svc.get_motor_ids_by_manu_criteria(self.MANU_ID)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getMotorIdsByManuIdCriteria2"]["manuId"] == 14

    def test_with_all_criteria_filters(
        self,
        httpx_mock: Any,
        motor_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = MotorService(**motor_svc_kwargs)
        svc.get_motor_ids_by_manu_criteria(
            self.MANU_ID,
            model_id=623,
            car_type=LinkageTargetType.PC_LCV,
            year_of_construction=2015,
            fuel_type_id=1,
            cylinder_capacity_from=2000,
            cylinder_capacity_to=3000,
            power_hp_from=200,
            power_hp_to=400,
            power_hp_type=True,
            favoured_list=FavoredList.FAVORED_ONLY,
            country="DE",
            country_group_flag=True,
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getMotorIdsByManuIdCriteria2"]
        assert inner["manuId"] == 14
        assert inner["modelId"] == 623
        assert inner["carType"] == "P"
        assert inner["yearOfConstruction"] == 2015
        assert inner["fuelTypeId"] == 1
        assert inner["cylinderCapacityFrom"] == 2000
        assert inner["cylinderCapacityTo"] == 3000
        assert inner["powerHpFrom"] == 200
        assert inner["powerHpTo"] == 400
        assert inner["powerHpType"] is True
        assert inner["favouredList"] == 1
        assert inner["country"] == "DE"
        assert inner["countryGroupFlag"] is True

    def test_minimal_params_excludes_none(
        self,
        httpx_mock: Any,
        motor_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = MotorService(**motor_svc_kwargs)
        svc.get_motor_ids_by_manu_criteria(self.MANU_ID)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getMotorIdsByManuIdCriteria2"]
        assert "modelId" not in inner
        assert "carType" not in inner
        assert "cylinderCapacityFrom" not in inner

    def test_empty_response(
        self,
        httpx_mock: Any,
        motor_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = MotorService(**motor_svc_kwargs)
        result = svc.get_motor_ids_by_manu_criteria(self.MANU_ID)

        assert result == []

    def test_auth_error(
        self,
        httpx_mock: Any,
        motor_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        svc = MotorService(**motor_svc_kwargs)

        with pytest.raises(TecdocAuthError):
            svc.get_motor_ids_by_manu_criteria(self.MANU_ID)


# ---------------------------------------------------------------------------
# Sync: get_motors_by_car_type_manu_term
# ---------------------------------------------------------------------------


class TestGetMotorsByCarTypeManuTerm:
    MANU_ID = 14

    def test_returns_motor_details_list(
        self,
        httpx_mock: Any,
        motor_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "motorId": 5001,
                            "motorCode": "N55B30",
                            "motorDescription": "3.0L Turbo I6",
                            "fuelTypeId": 1,
                            "fuelTypeName": "Petrol",
                            "cylinderCapacity": 2979,
                            "powerHp": 306,
                            "powerKw": 225,
                            "manuId": 14,
                            "manuName": "BMW",
                        },
                    ],
                },
                "status": 200,
            },
        )

        svc = MotorService(**motor_svc_kwargs)
        result = svc.get_motors_by_car_type_manu_term(self.MANU_ID)

        assert len(result) == 1
        assert isinstance(result[0], MotorDetails)
        assert result[0].motor_id == 5001
        assert result[0].motor_code == "N55B30"

    def test_sends_required_manu_id(
        self,
        httpx_mock: Any,
        motor_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = MotorService(**motor_svc_kwargs)
        svc.get_motors_by_car_type_manu_term(self.MANU_ID)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getMotorsByCarTypeManuIdTerm2"]["manuId"] == 14

    def test_with_all_filters(
        self,
        httpx_mock: Any,
        motor_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = MotorService(**motor_svc_kwargs)
        svc.get_motors_by_car_type_manu_term(
            self.MANU_ID,
            car_type=LinkageTargetType.PC_LCV,
            search_term="N55",
            model_id=623,
            year_of_construction=2012,
            fuel_type_id=1,
            cylinder_capacity_from=2500,
            cylinder_capacity_to=3500,
            power_hp_from=250,
            power_hp_to=350,
            power_hp_type=True,
            favoured_list=FavoredList.FAVORED_ONLY,
            country="FR",
            country_group_flag=False,
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getMotorsByCarTypeManuIdTerm2"]
        assert inner["manuId"] == 14
        assert inner["carType"] == "P"
        assert inner["searchTerm"] == "N55"
        assert inner["modelId"] == 623
        assert inner["fuelTypeId"] == 1
        assert inner["cylinderCapacityFrom"] == 2500
        assert inner["cylinderCapacityTo"] == 3500
        assert inner["powerHpFrom"] == 250
        assert inner["powerHpTo"] == 350
        assert inner["powerHpType"] is True
        assert inner["favouredList"] == 1
        assert inner["country"] == "FR"
        assert inner["countryGroupFlag"] is False

    def test_minimal_params_excludes_none(
        self,
        httpx_mock: Any,
        motor_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = MotorService(**motor_svc_kwargs)
        svc.get_motors_by_car_type_manu_term(self.MANU_ID)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getMotorsByCarTypeManuIdTerm2"]
        assert "carType" not in inner
        assert "searchTerm" not in inner
        assert "fuelTypeId" not in inner

    def test_empty_response(
        self,
        httpx_mock: Any,
        motor_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = MotorService(**motor_svc_kwargs)
        result = svc.get_motors_by_car_type_manu_term(self.MANU_ID)

        assert result == []

    def test_auth_error(
        self,
        httpx_mock: Any,
        motor_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        svc = MotorService(**motor_svc_kwargs)

        with pytest.raises(TecdocAuthError):
            svc.get_motors_by_car_type_manu_term(self.MANU_ID)


# ---------------------------------------------------------------------------
# Async: get_motor_by_ids
# ---------------------------------------------------------------------------


class TestAsyncGetMotorByIds:
    MOTOR_IDS: ClassVar[list[int]] = [5001]

    @pytest.mark.asyncio
    async def test_returns_motor_details(
        self,
        httpx_mock: Any,
        motor_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "motorId": 5001,
                            "motorCode": "N55B30",
                            "motorDescription": "3.0L Turbo I6",
                            "manuId": 14,
                            "manuName": "BMW",
                        },
                    ],
                },
                "status": 200,
            },
        )

        async with AsyncMotorService(**motor_svc_kwargs) as svc:
            result = await svc.get_motor_by_ids(self.MOTOR_IDS)

        assert len(result) == 1
        assert isinstance(result[0], MotorDetails)
        assert result[0].motor_id == 5001

    @pytest.mark.asyncio
    async def test_empty_response(
        self,
        httpx_mock: Any,
        motor_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        async with AsyncMotorService(**motor_svc_kwargs) as svc:
            result = await svc.get_motor_by_ids(self.MOTOR_IDS)

        assert result == []

    @pytest.mark.asyncio
    async def test_auth_error(
        self,
        httpx_mock: Any,
        motor_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        async with AsyncMotorService(**motor_svc_kwargs) as svc:
            with pytest.raises(TecdocAuthError):
                await svc.get_motor_by_ids(self.MOTOR_IDS)


# ---------------------------------------------------------------------------
# Async: get_motor_ids_by_manu_criteria
# ---------------------------------------------------------------------------


class TestAsyncGetMotorIdsByManuCriteria:
    MANU_ID = 14

    @pytest.mark.asyncio
    async def test_returns_motor_criteria(
        self,
        httpx_mock: Any,
        motor_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "motorId": 5001,
                            "manuId": 14,
                            "manuName": "BMW",
                            "fuelTypeName": "Petrol",
                            "motorCode": "N55B30",
                        },
                    ],
                },
                "status": 200,
            },
        )

        async with AsyncMotorService(**motor_svc_kwargs) as svc:
            result = await svc.get_motor_ids_by_manu_criteria(self.MANU_ID)

        assert len(result) == 1
        assert isinstance(result[0], MotorCriteria)
        assert result[0].motor_id == 5001

    @pytest.mark.asyncio
    async def test_auth_error(
        self,
        httpx_mock: Any,
        motor_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        async with AsyncMotorService(**motor_svc_kwargs) as svc:
            with pytest.raises(TecdocAuthError):
                await svc.get_motor_ids_by_manu_criteria(self.MANU_ID)


# ---------------------------------------------------------------------------
# Async: get_motors_by_car_type_manu_term
# ---------------------------------------------------------------------------


class TestAsyncGetMotorsByCarTypeManuTerm:
    MANU_ID = 14

    @pytest.mark.asyncio
    async def test_returns_motor_details(
        self,
        httpx_mock: Any,
        motor_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "motorId": 5001,
                            "motorCode": "N55B30",
                            "motorDescription": "3.0L Turbo I6",
                            "manuId": 14,
                            "manuName": "BMW",
                        },
                    ],
                },
                "status": 200,
            },
        )

        async with AsyncMotorService(**motor_svc_kwargs) as svc:
            result = await svc.get_motors_by_car_type_manu_term(self.MANU_ID)

        assert len(result) == 1
        assert isinstance(result[0], MotorDetails)
        assert result[0].motor_id == 5001

    @pytest.mark.asyncio
    async def test_auth_error(
        self,
        httpx_mock: Any,
        motor_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        async with AsyncMotorService(**motor_svc_kwargs) as svc:
            with pytest.raises(TecdocAuthError):
                await svc.get_motors_by_car_type_manu_term(self.MANU_ID)
