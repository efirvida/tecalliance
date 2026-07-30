"""Tests for VehicleService — linkage targets, criteria search, by IDs."""

from __future__ import annotations

import json
from typing import Any

import pytest

from tecdoc_client.enums import FavoredList, LinkageTargetType
from tecdoc_client.exceptions import TecdocAPIError, TecdocAuthError
from tecdoc_client.models.article import ArticleRecord, ArticleSearchResult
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        svc = VehicleService(**vehicle_svc_kwargs)

        with pytest.raises(TecdocAuthError):
            svc.get_linkage_targets()

    def test_api_error_body_status(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        result = svc.get_vehicle_ids_by_criteria()

        assert result == []

    def test_auth_error(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_vehicle_by_ids(
            [1],
            linkage_target_type=LinkageTargetType.CV,
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getVehicleByIds3"]
        assert inner["linkageTargetType"] == "O"

    def test_with_all_optional_params(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        svc = VehicleService(**vehicle_svc_kwargs)

        with pytest.raises(TecdocAuthError):
            svc.get_vehicle_by_ids([1])


# ---------------------------------------------------------------------------
# Sync: get_oe_articles_by_vin
# ---------------------------------------------------------------------------


class TestGetOeArticlesByVin:
    VIN = "WBA3A5C52DF341644"

    def test_returns_article_search_result(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "articles": [
                    {"articleId": 1, "articleNumber": "OE-100", "mfrName": "BMW"},
                    {"articleId": 2, "articleNumber": "OE-200", "mfrName": "BMW"},
                ],
                "totalMatchingArticles": 10,
                "maxAllowedPage": 2,
                "status": 200,
            },
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        result = svc.get_oe_articles_by_vin(self.VIN)

        assert isinstance(result, ArticleSearchResult)
        assert len(result.articles) == 2
        assert isinstance(result.articles[0], ArticleRecord)
        assert result.articles[0].article_id == 1
        assert result.total_matching_articles == 10
        assert result.max_allowed_page == 2

    def test_sends_vin_parameter(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"articles": [], "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_oe_articles_by_vin(self.VIN)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getOEArticlesByVIN"]["vin"] == self.VIN

    def test_with_pagination(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"articles": [], "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_oe_articles_by_vin(self.VIN, page=2, per_page=10)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getOEArticlesByVIN"]
        assert inner["page"] == 2
        assert inner["perPage"] == 10

    def test_with_country(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"articles": [], "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_oe_articles_by_vin(self.VIN, country="DE")

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getOEArticlesByVIN"]["country"] == "DE"

    def test_empty_response(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"articles": [], "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        result = svc.get_oe_articles_by_vin(self.VIN)

        assert result.articles == []
        assert result.total_matching_articles is None
        assert result.max_allowed_page is None


# ---------------------------------------------------------------------------
# Sync: get_vehicles_by_vin
# ---------------------------------------------------------------------------


class TestGetVehiclesByVin:
    VIN = "WBA3A5C52DF341644"

    def test_returns_list_of_vehicles(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"carId": 123, "manuId": 14, "manuName": "BMW", "modelName": "3 Series"},
                        {"carId": 456, "manuId": 14, "manuName": "BMW", "modelName": "5 Series"},
                    ],
                },
                "status": 200,
            },
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        result = svc.get_vehicles_by_vin(self.VIN)

        assert len(result) == 2
        assert isinstance(result[0], LinkageTargetDetails)
        assert result[0].car_id == 123
        assert result[1].car_id == 456

    def test_sends_vin_parameter(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_vehicles_by_vin(self.VIN)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getVehiclesByVIN"]["vin"] == self.VIN

    def test_with_all_optional_params(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_vehicles_by_vin(
            self.VIN,
            favoured_list=FavoredList.FAVORED_ONLY,
            country="FR",
            country_group_flag=True,
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getVehiclesByVIN"]
        assert inner["vin"] == self.VIN
        assert inner["favouredList"] == 1
        assert inner["country"] == "FR"
        assert inner["countryGroupFlag"] is True

    def test_empty_response(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        result = svc.get_vehicles_by_vin(self.VIN)

        assert result == []

    def test_auth_error(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        svc = VehicleService(**vehicle_svc_kwargs)

        with pytest.raises(TecdocAuthError):
            svc.get_vehicles_by_vin(self.VIN)


# ---------------------------------------------------------------------------
# Sync: get_vehicle_ids_by_k_type
# ---------------------------------------------------------------------------


class TestGetVehicleIdsByKType:
    def test_returns_vehicle_list(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"carId": 100, "manuId": 14, "manuName": "BMW"},
                    ],
                },
                "status": 200,
            },
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        result = svc.get_vehicle_ids_by_k_type(k_type_number=12345)

        assert len(result) == 1
        assert isinstance(result[0], LinkageTargetDetails)
        assert result[0].car_id == 100

    def test_sends_k_type_number(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_vehicle_ids_by_k_type(k_type_number=12345)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getVehicleIdsByKTypeNumber"]["kTypeNumber"] == 12345

    def test_with_all_optional_params(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_vehicle_ids_by_k_type(
            k_type_number=12345,
            favoured_list=FavoredList.FAVORED_ONLY,
            country="DE",
            country_group_flag=True,
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getVehicleIdsByKTypeNumber"]
        assert inner["kTypeNumber"] == 12345
        assert inner["favouredList"] == 1
        assert inner["country"] == "DE"
        assert inner["countryGroupFlag"] is True


# ---------------------------------------------------------------------------
# Sync: get_vehicle_ids_by_motor
# ---------------------------------------------------------------------------


class TestGetVehicleIdsByMotor:
    def test_returns_vehicle_list(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"carId": 100, "manuId": 14, "manuName": "BMW"},
                    ],
                },
                "status": 200,
            },
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        result = svc.get_vehicle_ids_by_motor(motor_id=42)

        assert len(result) == 1
        assert isinstance(result[0], LinkageTargetDetails)
        assert result[0].car_id == 100

    def test_sends_motor_id(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_vehicle_ids_by_motor(motor_id=42)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getVehicleIdsByMotor2"]["motorId"] == 42

    def test_with_optional_params(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_vehicle_ids_by_motor(
            motor_id=42,
            favoured_list=FavoredList.FAVORED_ONLY,
            country="DE",
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getVehicleIdsByMotor2"]
        assert inner["motorId"] == 42
        assert inner["favouredList"] == 1
        assert inner["country"] == "DE"


# ---------------------------------------------------------------------------
# Sync: get_vehicle_ids_by_mark
# ---------------------------------------------------------------------------


class TestGetVehicleIdsByMark:
    def test_returns_vehicle_list(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"carId": 100, "manuId": 14, "manuName": "BMW"},
                    ],
                },
                "status": 200,
            },
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        result = svc.get_vehicle_ids_by_mark(mark_id=7)

        assert len(result) == 1
        assert isinstance(result[0], LinkageTargetDetails)
        assert result[0].car_id == 100

    def test_sends_mark_id(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_vehicle_ids_by_mark(mark_id=7)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getVehicleIdsByMark"]["markId"] == 7

    def test_with_optional_params(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_vehicle_ids_by_mark(
            mark_id=7,
            favoured_list=FavoredList.FAVORED_ONLY,
            country="DE",
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getVehicleIdsByMark"]
        assert inner["markId"] == 7
        assert inner["favouredList"] == 1
        assert inner["country"] == "DE"


# ---------------------------------------------------------------------------
# Sync: get_vehicle_ids_by_vendor
# ---------------------------------------------------------------------------


class TestGetVehicleIdsByVendor:
    def test_returns_vehicle_list(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"carId": 100, "manuId": 14, "manuName": "BMW"},
                    ],
                },
                "status": 200,
            },
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        result = svc.get_vehicle_ids_by_vendor(vendor_id=14)

        assert len(result) == 1
        assert isinstance(result[0], LinkageTargetDetails)
        assert result[0].car_id == 100

    def test_sends_vendor_id(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_vehicle_ids_by_vendor(vendor_id=14)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getVehicleIdsByVendorId2"]["vendorId"] == 14

    def test_with_optional_params(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_vehicle_ids_by_vendor(
            vendor_id=14,
            favoured_list=FavoredList.FAVORED_ONLY,
            country="DE",
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getVehicleIdsByVendorId2"]
        assert inner["vendorId"] == 14
        assert inner["favouredList"] == 1
        assert inner["country"] == "DE"


# ---------------------------------------------------------------------------
# Sync: get_vehicle_by_ids4
# ---------------------------------------------------------------------------


class TestGetVehicleByIds4:
    def test_returns_vehicle_list(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"carId": 100, "manuId": 14, "manuName": "BMW"},
                    ],
                },
                "status": 200,
            },
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        result = svc.get_vehicle_by_ids4([100])

        assert len(result) == 1
        assert isinstance(result[0], LinkageTargetDetails)
        assert result[0].car_id == 100

    def test_car_ids_wrapped_in_array(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_vehicle_by_ids4([1, 2, 3])

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getVehicleByIds4"]
        assert inner["carIds"] == {"array": [1, 2, 3]}

    def test_with_all_optional_params(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_vehicle_by_ids4(
            [1, 2],
            linkage_target_type=LinkageTargetType.CV,
            favoured_list=FavoredList.FAVORED_ONLY,
            country="DE",
            countries_car_selection="DE",
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getVehicleByIds4"]
        assert inner["linkageTargetType"] == "O"
        assert inner["favouredList"] == 1
        assert inner["country"] == "DE"
        assert inner["countriesCarSelection"] == "DE"


# ---------------------------------------------------------------------------
# Sync: get_vehicles_by_key_number_plates
# ---------------------------------------------------------------------------


class TestGetVehiclesByKeyNumberPlates:
    def test_returns_vehicle_list(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"carId": 100, "manuId": 14, "manuName": "BMW"},
                    ],
                },
                "status": 200,
            },
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        result = svc.get_vehicles_by_key_number_plates(
            key_system_number=12345,
            key_system_type="K",
        )

        assert len(result) == 1
        assert isinstance(result[0], LinkageTargetDetails)
        assert result[0].car_id == 100

    def test_sends_key_params(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_vehicles_by_key_number_plates(
            key_system_number=12345,
            key_system_type="K",
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getVehiclesByKeyNumberPlates"]
        assert inner["keySystemNumber"] == 12345
        assert inner["keySystemType"] == "K"

    def test_with_all_optional_params(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = VehicleService(**vehicle_svc_kwargs)
        svc.get_vehicles_by_key_number_plates(
            key_system_number=12345,
            key_system_type="K",
            favoured_list=FavoredList.FAVORED_ONLY,
            country="DE",
            country_group_flag=True,
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getVehiclesByKeyNumberPlates"]
        assert inner["keySystemNumber"] == 12345
        assert inner["keySystemType"] == "K"
        assert inner["favouredList"] == 1
        assert inner["country"] == "DE"
        assert inner["countryGroupFlag"] is True


# ---------------------------------------------------------------------------
# Async: get_linkage_targets
# ---------------------------------------------------------------------------


class TestAsyncGetLinkageTargets:
    @pytest.mark.asyncio
    async def test_returns_list_of_linkage_targets(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            result = await svc.get_vehicle_ids_by_criteria()

        assert result == []

    @pytest.mark.asyncio
    async def test_auth_error(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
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
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            result = await svc.get_vehicle_by_ids([])

        assert result == []

    @pytest.mark.asyncio
    async def test_auth_error(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            with pytest.raises(TecdocAuthError):
                await svc.get_vehicle_by_ids([1])


# ---------------------------------------------------------------------------
# Async: get_oe_articles_by_vin
# ---------------------------------------------------------------------------


class TestAsyncGetOeArticlesByVin:
    VIN = "WBA3A5C52DF341644"

    @pytest.mark.asyncio
    async def test_returns_article_search_result(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "articles": [
                    {"articleId": 1, "articleNumber": "OE-100", "mfrName": "BMW"},
                ],
                "totalMatchingArticles": 5,
                "maxAllowedPage": 1,
                "status": 200,
            },
        )

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            result = await svc.get_oe_articles_by_vin(self.VIN)

        assert isinstance(result, ArticleSearchResult)
        assert len(result.articles) == 1
        assert isinstance(result.articles[0], ArticleRecord)
        assert result.total_matching_articles == 5

    @pytest.mark.asyncio
    async def test_empty_response(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"articles": [], "status": 200},
        )

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            result = await svc.get_oe_articles_by_vin(self.VIN)

        assert result.articles == []

    @pytest.mark.asyncio
    async def test_auth_error(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            with pytest.raises(TecdocAuthError):
                await svc.get_oe_articles_by_vin(self.VIN)


# ---------------------------------------------------------------------------
# Async: get_vehicles_by_vin
# ---------------------------------------------------------------------------


class TestAsyncGetVehiclesByVin:
    VIN = "WBA3A5C52DF341644"

    @pytest.mark.asyncio
    async def test_returns_vehicle_list(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"carId": 123, "manuId": 14, "manuName": "BMW"},
                    ],
                },
                "status": 200,
            },
        )

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            result = await svc.get_vehicles_by_vin(self.VIN)

        assert len(result) == 1
        assert isinstance(result[0], LinkageTargetDetails)
        assert result[0].car_id == 123

    @pytest.mark.asyncio
    async def test_empty_response(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            result = await svc.get_vehicles_by_vin(self.VIN)

        assert result == []

    @pytest.mark.asyncio
    async def test_auth_error(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            with pytest.raises(TecdocAuthError):
                await svc.get_vehicles_by_vin(self.VIN)


# ---------------------------------------------------------------------------
# Async: get_vehicle_ids_by_k_type
# ---------------------------------------------------------------------------


class TestAsyncGetVehicleIdsByKType:
    @pytest.mark.asyncio
    async def test_returns_vehicle_list(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"carId": 100, "manuId": 14, "manuName": "BMW"},
                    ],
                },
                "status": 200,
            },
        )

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            result = await svc.get_vehicle_ids_by_k_type(k_type_number=12345)

        assert len(result) == 1
        assert isinstance(result[0], LinkageTargetDetails)
        assert result[0].car_id == 100

    @pytest.mark.asyncio
    async def test_auth_error(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            with pytest.raises(TecdocAuthError):
                await svc.get_vehicle_ids_by_k_type(k_type_number=12345)


# ---------------------------------------------------------------------------
# Async: get_vehicle_ids_by_motor
# ---------------------------------------------------------------------------


class TestAsyncGetVehicleIdsByMotor:
    @pytest.mark.asyncio
    async def test_returns_vehicle_list(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"carId": 100, "manuId": 14, "manuName": "BMW"},
                    ],
                },
                "status": 200,
            },
        )

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            result = await svc.get_vehicle_ids_by_motor(motor_id=42)

        assert len(result) == 1
        assert isinstance(result[0], LinkageTargetDetails)
        assert result[0].car_id == 100

    @pytest.mark.asyncio
    async def test_auth_error(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            with pytest.raises(TecdocAuthError):
                await svc.get_vehicle_ids_by_motor(motor_id=42)


# ---------------------------------------------------------------------------
# Async: get_vehicle_ids_by_mark
# ---------------------------------------------------------------------------


class TestAsyncGetVehicleIdsByMark:
    @pytest.mark.asyncio
    async def test_returns_vehicle_list(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"carId": 100, "manuId": 14, "manuName": "BMW"},
                    ],
                },
                "status": 200,
            },
        )

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            result = await svc.get_vehicle_ids_by_mark(mark_id=7)

        assert len(result) == 1
        assert isinstance(result[0], LinkageTargetDetails)
        assert result[0].car_id == 100

    @pytest.mark.asyncio
    async def test_auth_error(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            with pytest.raises(TecdocAuthError):
                await svc.get_vehicle_ids_by_mark(mark_id=7)


# ---------------------------------------------------------------------------
# Async: get_vehicle_ids_by_vendor
# ---------------------------------------------------------------------------


class TestAsyncGetVehicleIdsByVendor:
    @pytest.mark.asyncio
    async def test_returns_vehicle_list(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"carId": 100, "manuId": 14, "manuName": "BMW"},
                    ],
                },
                "status": 200,
            },
        )

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            result = await svc.get_vehicle_ids_by_vendor(vendor_id=14)

        assert len(result) == 1
        assert isinstance(result[0], LinkageTargetDetails)
        assert result[0].car_id == 100

    @pytest.mark.asyncio
    async def test_auth_error(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            with pytest.raises(TecdocAuthError):
                await svc.get_vehicle_ids_by_vendor(vendor_id=14)


# ---------------------------------------------------------------------------
# Async: get_vehicle_by_ids4
# ---------------------------------------------------------------------------


class TestAsyncGetVehicleByIds4:
    @pytest.mark.asyncio
    async def test_returns_vehicle_list(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"carId": 100, "manuId": 14, "manuName": "BMW"},
                    ],
                },
                "status": 200,
            },
        )

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            result = await svc.get_vehicle_by_ids4([100])

        assert len(result) == 1
        assert isinstance(result[0], LinkageTargetDetails)
        assert result[0].car_id == 100

    @pytest.mark.asyncio
    async def test_car_ids_wrapped_in_array(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            await svc.get_vehicle_by_ids4([1, 2, 3])

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getVehicleByIds4"]
        assert inner["carIds"] == {"array": [1, 2, 3]}

    @pytest.mark.asyncio
    async def test_empty_response(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            result = await svc.get_vehicle_by_ids4([])

        assert result == []

    @pytest.mark.asyncio
    async def test_auth_error(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            with pytest.raises(TecdocAuthError):
                await svc.get_vehicle_by_ids4([1])


# ---------------------------------------------------------------------------
# Async: get_vehicles_by_key_number_plates
# ---------------------------------------------------------------------------


class TestAsyncGetVehiclesByKeyNumberPlates:
    @pytest.mark.asyncio
    async def test_returns_vehicle_list(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"carId": 100, "manuId": 14, "manuName": "BMW"},
                    ],
                },
                "status": 200,
            },
        )

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            result = await svc.get_vehicles_by_key_number_plates(
                key_system_number=12345,
                key_system_type="K",
            )

        assert len(result) == 1
        assert isinstance(result[0], LinkageTargetDetails)
        assert result[0].car_id == 100

    @pytest.mark.asyncio
    async def test_auth_error(
        self,
        httpx_mock: Any,
        vehicle_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        async with AsyncVehicleService(**vehicle_svc_kwargs) as svc:
            with pytest.raises(TecdocAuthError):
                await svc.get_vehicles_by_key_number_plates(
                    key_system_number=12345,
                    key_system_type="K",
                )
