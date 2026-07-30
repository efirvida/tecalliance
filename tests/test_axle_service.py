"""Tests for AxleService — axle by IDs, brake sizes, key numbers, criteria."""

from __future__ import annotations

import json
from typing import Any, ClassVar

import pytest

from tecdoc_client.enums import FavoredList, LinkageTargetType
from tecdoc_client.exceptions import TecdocAuthError
from tecdoc_client.models.vehicle import AxleBrakeSize, AxleDetails, AxleKeyNumber
from tecdoc_client.services.axle_service import (
    AsyncAxleService,
    AxleService,
)

# ---------------------------------------------------------------------------
# Sync: get_axle_by_ids
# ---------------------------------------------------------------------------


class TestGetAxleByIds:
    AXLE_IDS: ClassVar[list[int]] = [101, 102]

    def test_returns_axle_details_list(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "axleId": 101,
                            "axleDescription": "Front Axle",
                            "brakeSizeId": 5,
                            "brakeSizeDescription": "280mm",
                            "bodyType": "Sedan",
                            "tonnageFrom": 1.5,
                            "tonnageTo": 2.0,
                            "yearOfConstruction": 2018,
                            "manuId": 14,
                            "manuName": "BMW",
                            "sortNumber": 1,
                        },
                        {
                            "axleId": 102,
                            "axleDescription": "Rear Axle",
                            "manuId": 14,
                            "manuName": "BMW",
                            "sortNumber": 2,
                        },
                    ],
                },
                "status": 200,
            },
        )

        svc = AxleService(**axle_svc_kwargs)
        result = svc.get_axle_by_ids(self.AXLE_IDS)

        assert len(result) == 2
        assert isinstance(result[0], AxleDetails)
        assert result[0].axle_id == 101
        assert result[0].axle_description == "Front Axle"
        assert result[0].brake_size_id == 5
        assert result[1].axle_id == 102
        assert result[1].axle_description == "Rear Axle"

    def test_wraps_ids_in_array_param(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = AxleService(**axle_svc_kwargs)
        svc.get_axle_by_ids(self.AXLE_IDS)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getAxleByIds2"]
        assert inner["axleIds"] == {"array": [101, 102]}
        assert inner["linkageTargetType"] == "A"

    def test_with_optional_filters(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = AxleService(**axle_svc_kwargs)
        svc.get_axle_by_ids(
            self.AXLE_IDS,
            favoured_list=FavoredList.FAVORED_ONLY,
            country="FR",
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getAxleByIds2"]
        assert inner["favouredList"] == 1
        assert inner["country"] == "FR"

    def test_empty_response(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = AxleService(**axle_svc_kwargs)
        result = svc.get_axle_by_ids(self.AXLE_IDS)

        assert result == []

    def test_auth_error(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        svc = AxleService(**axle_svc_kwargs)

        with pytest.raises(TecdocAuthError):
            svc.get_axle_by_ids(self.AXLE_IDS)


# ---------------------------------------------------------------------------
# Sync: get_axle_brake_sizes
# ---------------------------------------------------------------------------


class TestGetAxleBrakeSizes:
    AXLE_ID = 101

    def test_returns_brake_sizes(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "brakeSizeId": 5,
                            "brakeSizeDescription": "280mm",
                            "axleId": 101,
                        },
                        {
                            "brakeSizeId": 6,
                            "brakeSizeDescription": "300mm",
                            "axleId": 101,
                        },
                    ],
                },
                "status": 200,
            },
        )

        svc = AxleService(**axle_svc_kwargs)
        result = svc.get_axle_brake_sizes(self.AXLE_ID)

        assert len(result) == 2
        assert isinstance(result[0], AxleBrakeSize)
        assert result[0].brake_size_id == 5
        assert result[0].brake_size_description == "280mm"
        assert result[1].brake_size_id == 6

    def test_sends_axle_id(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = AxleService(**axle_svc_kwargs)
        svc.get_axle_brake_sizes(self.AXLE_ID)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getAxleBrakeSizes"]["axleId"] == 101

    def test_empty_response(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = AxleService(**axle_svc_kwargs)
        result = svc.get_axle_brake_sizes(self.AXLE_ID)

        assert result == []

    def test_auth_error(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        svc = AxleService(**axle_svc_kwargs)

        with pytest.raises(TecdocAuthError):
            svc.get_axle_brake_sizes(self.AXLE_ID)


# ---------------------------------------------------------------------------
# Sync: get_axle_key_numbers
# ---------------------------------------------------------------------------


class TestGetAxleKeyNumbers:
    def test_returns_key_numbers(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "axleKeyNumber": "KA-001",
                            "axleKeyNumberDescription": "Key A",
                            "axleId": 101,
                            "manuId": 14,
                            "modelId": 623,
                        },
                        {
                            "axleKeyNumber": "KA-002",
                            "axleKeyNumberDescription": "Key B",
                            "axleId": 102,
                            "manuId": 14,
                            "modelId": 623,
                        },
                    ],
                },
                "status": 200,
            },
        )

        svc = AxleService(**axle_svc_kwargs)
        result = svc.get_axle_key_numbers(manu_id=14)

        assert len(result) == 2
        assert isinstance(result[0], AxleKeyNumber)
        assert result[0].axle_key_number == "KA-001"
        assert result[0].axle_id == 101
        assert result[1].axle_key_number == "KA-002"

    def test_sends_optional_params(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = AxleService(**axle_svc_kwargs)
        svc.get_axle_key_numbers(manu_id=14, model_id=623)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getAxleKeyNumbers"]
        assert inner["manuId"] == 14
        assert inner["modelId"] == 623

    def test_minimal_params_excludes_none(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = AxleService(**axle_svc_kwargs)
        svc.get_axle_key_numbers()

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getAxleKeyNumbers"]
        assert "manuId" not in inner
        assert "modelId" not in inner
        assert "favouredList" not in inner

    def test_empty_response(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = AxleService(**axle_svc_kwargs)
        result = svc.get_axle_key_numbers()

        assert result == []

    def test_auth_error(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        svc = AxleService(**axle_svc_kwargs)

        with pytest.raises(TecdocAuthError):
            svc.get_axle_key_numbers()


# ---------------------------------------------------------------------------
# Sync: get_axle_id_by_key_number
# ---------------------------------------------------------------------------


class TestGetAxleIdByKeyNumber:
    KEY_NUMBER = "KA-001"

    def test_returns_raw_dicts(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"axleId": 101, "axleKeyNumber": "KA-001"},
                        {"axleId": 102, "axleKeyNumber": "KA-001"},
                    ],
                },
                "status": 200,
            },
        )

        svc = AxleService(**axle_svc_kwargs)
        result = svc.get_axle_id_by_key_number(self.KEY_NUMBER)

        assert len(result) == 2
        assert result[0]["axleId"] == 101
        assert result[1]["axleId"] == 102

    def test_sends_key_number(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = AxleService(**axle_svc_kwargs)
        svc.get_axle_id_by_key_number(self.KEY_NUMBER)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getAxleIdByKeyNumber"]["axleKeyNumber"] == self.KEY_NUMBER

    def test_empty_response(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = AxleService(**axle_svc_kwargs)
        result = svc.get_axle_id_by_key_number(self.KEY_NUMBER)

        assert result == []

    def test_auth_error(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        svc = AxleService(**axle_svc_kwargs)

        with pytest.raises(TecdocAuthError):
            svc.get_axle_id_by_key_number(self.KEY_NUMBER)


# ---------------------------------------------------------------------------
# Sync: get_axle_id_by_type_man_criteria
# ---------------------------------------------------------------------------


class TestGetAxleIdByTypeManCriteria:
    MANU_ID = 14
    MODEL_ID = 623

    def test_returns_raw_dicts(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"axleId": 101, "manuId": 14, "modelId": 623},
                        {"axleId": 102, "manuId": 14, "modelId": 623},
                    ],
                },
                "status": 200,
            },
        )

        svc = AxleService(**axle_svc_kwargs)
        result = svc.get_axle_id_by_type_man_criteria(self.MANU_ID, self.MODEL_ID)

        assert len(result) == 2
        assert result[0]["axleId"] == 101

    def test_sends_required_params(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = AxleService(**axle_svc_kwargs)
        svc.get_axle_id_by_type_man_criteria(self.MANU_ID, self.MODEL_ID)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getAxleIdByTypeManCriteria3"]
        assert inner["manuId"] == 14
        assert inner["modelId"] == 623

    def test_with_optional_filters(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = AxleService(**axle_svc_kwargs)
        svc.get_axle_id_by_type_man_criteria(
            self.MANU_ID,
            self.MODEL_ID,
            car_type=LinkageTargetType.CV,
            year_of_construction=2020,
            favoured_list=FavoredList.FAVORED_ONLY,
            country_group_flag=True,
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getAxleIdByTypeManCriteria3"]
        assert inner["carType"] == "O"
        assert inner["yearOfConstruction"] == 2020
        assert inner["favouredList"] == 1
        assert inner["countryGroupFlag"] is True

    def test_empty_response(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = AxleService(**axle_svc_kwargs)
        result = svc.get_axle_id_by_type_man_criteria(self.MANU_ID, self.MODEL_ID)

        assert result == []

    def test_auth_error(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        svc = AxleService(**axle_svc_kwargs)

        with pytest.raises(TecdocAuthError):
            svc.get_axle_id_by_type_man_criteria(self.MANU_ID, self.MODEL_ID)


# ---------------------------------------------------------------------------
# Async: get_axle_by_ids
# ---------------------------------------------------------------------------


class TestAsyncGetAxleByIds:
    AXLE_IDS: ClassVar[list[int]] = [101]

    @pytest.mark.asyncio
    async def test_returns_axle_details(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "axleId": 101,
                            "axleDescription": "Front Axle",
                            "manuId": 14,
                            "manuName": "BMW",
                        },
                    ],
                },
                "status": 200,
            },
        )

        async with AsyncAxleService(**axle_svc_kwargs) as svc:
            result = await svc.get_axle_by_ids(self.AXLE_IDS)

        assert len(result) == 1
        assert isinstance(result[0], AxleDetails)
        assert result[0].axle_id == 101

    @pytest.mark.asyncio
    async def test_empty_response(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        async with AsyncAxleService(**axle_svc_kwargs) as svc:
            result = await svc.get_axle_by_ids(self.AXLE_IDS)

        assert result == []

    @pytest.mark.asyncio
    async def test_auth_error(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        async with AsyncAxleService(**axle_svc_kwargs) as svc:
            with pytest.raises(TecdocAuthError):
                await svc.get_axle_by_ids(self.AXLE_IDS)


# ---------------------------------------------------------------------------
# Async: get_axle_brake_sizes
# ---------------------------------------------------------------------------


class TestAsyncGetAxleBrakeSizes:
    AXLE_ID = 101

    @pytest.mark.asyncio
    async def test_returns_brake_sizes(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "brakeSizeId": 5,
                            "brakeSizeDescription": "280mm",
                            "axleId": 101,
                        },
                    ],
                },
                "status": 200,
            },
        )

        async with AsyncAxleService(**axle_svc_kwargs) as svc:
            result = await svc.get_axle_brake_sizes(self.AXLE_ID)

        assert len(result) == 1
        assert isinstance(result[0], AxleBrakeSize)
        assert result[0].brake_size_id == 5

    @pytest.mark.asyncio
    async def test_auth_error(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        async with AsyncAxleService(**axle_svc_kwargs) as svc:
            with pytest.raises(TecdocAuthError):
                await svc.get_axle_brake_sizes(self.AXLE_ID)


# ---------------------------------------------------------------------------
# Async: get_axle_key_numbers
# ---------------------------------------------------------------------------


class TestAsyncGetAxleKeyNumbers:
    @pytest.mark.asyncio
    async def test_returns_key_numbers(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "axleKeyNumber": "KA-001",
                            "axleKeyNumberDescription": "Key A",
                            "axleId": 101,
                        },
                    ],
                },
                "status": 200,
            },
        )

        async with AsyncAxleService(**axle_svc_kwargs) as svc:
            result = await svc.get_axle_key_numbers()

        assert len(result) == 1
        assert isinstance(result[0], AxleKeyNumber)
        assert result[0].axle_key_number == "KA-001"

    @pytest.mark.asyncio
    async def test_auth_error(
        self,
        httpx_mock: Any,
        axle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        async with AsyncAxleService(**axle_svc_kwargs) as svc:
            with pytest.raises(TecdocAuthError):
                await svc.get_axle_key_numbers()
