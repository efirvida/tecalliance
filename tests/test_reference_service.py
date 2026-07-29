"""Tests for ReferenceService — manufacturers, model series, brands, languages, countries."""

from __future__ import annotations

import json
from typing import Any

import pytest

from tecdoc_client.enums import CountryGroupFlag, FavoredList, LinkageTargetType
from tecdoc_client.exceptions import TecdocAPIError, TecdocAuthError
from tecdoc_client.models.reference import (
    Brand,
    Country,
    Language,
    Manufacturer,
    ModelSeries,
    Version,
)
from tecdoc_client.services.reference_service import (
    AsyncReferenceService,
    ReferenceService,
)


@pytest.fixture
def ref_svc_kwargs(base_service_kwargs: dict[str, Any]) -> dict[str, Any]:
    """Default kwargs for constructing ReferenceService / AsyncReferenceService."""
    return base_service_kwargs


# ---------------------------------------------------------------------------
# Sync: get_manufacturers
# ---------------------------------------------------------------------------

class TestGetManufacturers:
    def test_returns_list_of_manufacturers(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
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

        svc = ReferenceService(**ref_svc_kwargs)
        result = svc.get_manufacturers()

        assert len(result) == 2
        assert isinstance(result[0], Manufacturer)
        assert result[0].manu_id == 14
        assert result[0].manu_name == "BMW"
        assert result[1].manu_id == 25
        assert result[1].manu_name == "Audi"

    def test_request_body_contains_operation_name(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ReferenceService(**ref_svc_kwargs)
        svc.get_manufacturers()

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert "getManufacturers" in body

    def test_default_params_injected(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        kwargs = {**ref_svc_kwargs, "provider": 99, "lang": "fr", "country": "GB"}
        svc = ReferenceService(**kwargs)
        svc.get_manufacturers()

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getManufacturers"]
        assert inner["provider"] == 99
        assert inner["lang"] == "fr"
        assert inner["country"] == "GB"

    def test_favoured_list_param(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ReferenceService(**ref_svc_kwargs)
        svc.get_manufacturers(favoured_list=FavoredList.FAVORED_ONLY)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getManufacturers"]["favouredList"] == 1

    def test_favoured_list_all_sends_null(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ReferenceService(**ref_svc_kwargs)
        svc.get_manufacturers(favoured_list=FavoredList.ALL)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getManufacturers"]["favouredList"] is None

    def test_linking_target_type_param(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ReferenceService(**ref_svc_kwargs)
        svc.get_manufacturers(linking_target_type=LinkageTargetType.PC)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getManufacturers"]["linkingTargetType"] == "P"

    def test_country_override(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ReferenceService(**ref_svc_kwargs)
        svc.get_manufacturers(country="FR")

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getManufacturers"]["country"] == "FR"

    def test_country_group_flag(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ReferenceService(**ref_svc_kwargs)
        svc.get_manufacturers(country_group_flag=CountryGroupFlag.EUROPEAN)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getManufacturers"]["countryGroupFlag"] is True

    def test_empty_response(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ReferenceService(**ref_svc_kwargs)
        result = svc.get_manufacturers()

        assert result == []

    def test_auth_error(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        svc = ReferenceService(**ref_svc_kwargs)

        with pytest.raises(TecdocAuthError):
            svc.get_manufacturers()

    def test_api_error_body_status(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            status_code=200,
            json={"status": 400, "statusText": "Invalid parameter"},
        )

        svc = ReferenceService(**ref_svc_kwargs)

        with pytest.raises(TecdocAPIError, match="Invalid parameter"):
            svc.get_manufacturers()


# ---------------------------------------------------------------------------
# Sync: get_model_series
# ---------------------------------------------------------------------------

class TestGetModelSeries:
    def test_returns_list_of_model_series(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "modelId": 623,
                            "modelName": "3 Series",
                            "yearOfConstructionFrom": 2018,
                            "yearOfConstructionTo": 2024,
                        },
                    ]
                },
                "status": 200,
            },
        )

        svc = ReferenceService(**ref_svc_kwargs)
        result = svc.get_model_series(manu_id=14)

        assert len(result) == 1
        assert isinstance(result[0], ModelSeries)
        assert result[0].model_id == 623
        assert result[0].model_name == "3 Series"
        assert result[0].year_of_construction_from == 2018
        assert result[0].year_of_construction_to == 2024

    def test_manu_id_in_request_body(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ReferenceService(**ref_svc_kwargs)
        svc.get_model_series(manu_id=14)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getModelSeries"]["manuId"] == 14

    def test_empty_response(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ReferenceService(**ref_svc_kwargs)
        result = svc.get_model_series(manu_id=999)

        assert result == []


# ---------------------------------------------------------------------------
# Sync: get_brands
# ---------------------------------------------------------------------------

class TestGetBrands:
    def test_returns_list_of_brands(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"brandId": 1, "brandName": "BMW"},
                        {"brandId": 2, "brandName": "MINI"},
                    ]
                },
                "status": 200,
            },
        )

        svc = ReferenceService(**ref_svc_kwargs)
        result = svc.get_brands()

        assert len(result) == 2
        assert isinstance(result[0], Brand)
        assert result[0].brand_id == 1
        assert result[0].brand_name == "BMW"

    def test_request_body_operation_name(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ReferenceService(**ref_svc_kwargs)
        svc.get_brands()

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert "getBrands" in body

    def test_country_filter(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ReferenceService(**ref_svc_kwargs)
        svc.get_brands(country="IT")

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getBrands"]["country"] == "IT"

    def test_empty_response(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ReferenceService(**ref_svc_kwargs)
        result = svc.get_brands()

        assert result == []


# ---------------------------------------------------------------------------
# Sync: get_languages
# ---------------------------------------------------------------------------

class TestGetLanguages:
    def test_returns_list_of_languages(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"langCode": "en", "langDescription": "English"},
                        {"langCode": "de", "langDescription": "German"},
                    ]
                },
                "status": 200,
            },
        )

        svc = ReferenceService(**ref_svc_kwargs)
        result = svc.get_languages()

        assert len(result) == 2
        assert isinstance(result[0], Language)
        assert result[0].lang_code == "en"
        assert result[0].lang_description == "English"

    def test_empty_response(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ReferenceService(**ref_svc_kwargs)
        result = svc.get_languages()

        assert result == []


# ---------------------------------------------------------------------------
# Sync: get_countries
# ---------------------------------------------------------------------------

class TestGetCountries:
    def test_returns_list_of_countries(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "countryCode": "DE",
                            "countryDescription": "Germany",
                            "countryCodeIso2": "DE",
                        },
                        {
                            "countryCode": "FR",
                            "countryDescription": "France",
                            "countryCodeIso2": "FR",
                        },
                    ]
                },
                "status": 200,
            },
        )

        svc = ReferenceService(**ref_svc_kwargs)
        result = svc.get_countries()

        assert len(result) == 2
        assert isinstance(result[0], Country)
        assert result[0].country_code == "DE"
        assert result[0].country_description == "Germany"
        assert result[0].country_code_iso2 == "DE"

    def test_country_group_flag_european(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ReferenceService(**ref_svc_kwargs)
        svc.get_countries(country_group_flag=CountryGroupFlag.EUROPEAN)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert body["getCountries"]["countryGroupFlag"] is True

    def test_empty_response(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ReferenceService(**ref_svc_kwargs)
        result = svc.get_countries()

        assert result == []


# ---------------------------------------------------------------------------
# Sync: get_version
# ---------------------------------------------------------------------------

class TestGetVersion:
    def test_returns_single_version(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "version": "2025.07",
                            "buildDate": "2025-07-29",
                            "buildNumber": 12345,
                        }
                    ]
                },
                "status": 200,
            },
        )

        svc = ReferenceService(**ref_svc_kwargs)
        result = svc.get_version()

        assert isinstance(result, Version)
        assert result.version == "2025.07"
        assert result.build_date == "2025-07-29"
        assert result.build_number == 12345

    def test_request_body_operation_name(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"version": "1.0", "buildDate": "2025-01-01", "buildNumber": 1}
                    ]
                },
                "status": 200,
            },
        )

        svc = ReferenceService(**ref_svc_kwargs)
        svc.get_version()

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert "getVersion" in body


# ---------------------------------------------------------------------------
# Async: get_manufacturers
# ---------------------------------------------------------------------------

class TestAsyncGetManufacturers:
    @pytest.mark.asyncio
    async def test_returns_list_of_manufacturers(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [{"manuId": 14, "manuName": "BMW"}],
                },
                "status": 200,
            },
        )

        async with AsyncReferenceService(**ref_svc_kwargs) as svc:
            result = await svc.get_manufacturers()

        assert len(result) == 1
        assert isinstance(result[0], Manufacturer)
        assert result[0].manu_id == 14

    @pytest.mark.asyncio
    async def test_empty_response(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        async with AsyncReferenceService(**ref_svc_kwargs) as svc:
            result = await svc.get_manufacturers()

        assert result == []

    @pytest.mark.asyncio
    async def test_auth_error(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        async with AsyncReferenceService(**ref_svc_kwargs) as svc:
            with pytest.raises(TecdocAuthError):
                await svc.get_manufacturers()


# ---------------------------------------------------------------------------
# Async: get_model_series
# ---------------------------------------------------------------------------

class TestAsyncGetModelSeries:
    @pytest.mark.asyncio
    async def test_returns_list_of_model_series(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"modelId": 623, "modelName": "3 Series"},
                    ]
                },
                "status": 200,
            },
        )

        async with AsyncReferenceService(**ref_svc_kwargs) as svc:
            result = await svc.get_model_series(manu_id=14)

        assert len(result) == 1
        assert result[0].model_id == 623


# ---------------------------------------------------------------------------
# Async: get_brands
# ---------------------------------------------------------------------------

class TestAsyncGetBrands:
    @pytest.mark.asyncio
    async def test_returns_list_of_brands(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [{"brandId": 1, "brandName": "BMW"}],
                },
                "status": 200,
            },
        )

        async with AsyncReferenceService(**ref_svc_kwargs) as svc:
            result = await svc.get_brands()

        assert len(result) == 1
        assert result[0].brand_id == 1


# ---------------------------------------------------------------------------
# Async: get_languages
# ---------------------------------------------------------------------------

class TestAsyncGetLanguages:
    @pytest.mark.asyncio
    async def test_returns_list_of_languages(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [{"langCode": "en", "langDescription": "English"}],
                },
                "status": 200,
            },
        )

        async with AsyncReferenceService(**ref_svc_kwargs) as svc:
            result = await svc.get_languages()

        assert len(result) == 1
        assert result[0].lang_code == "en"


# ---------------------------------------------------------------------------
# Async: get_countries
# ---------------------------------------------------------------------------

class TestAsyncGetCountries:
    @pytest.mark.asyncio
    async def test_returns_list_of_countries(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"countryCode": "DE", "countryDescription": "Germany"},
                    ]
                },
                "status": 200,
            },
        )

        async with AsyncReferenceService(**ref_svc_kwargs) as svc:
            result = await svc.get_countries()

        assert len(result) == 1
        assert result[0].country_code == "DE"


# ---------------------------------------------------------------------------
# Async: get_version
# ---------------------------------------------------------------------------

class TestAsyncGetVersion:
    @pytest.mark.asyncio
    async def test_returns_single_version(
        self, httpx_mock: Any, ref_svc_kwargs: dict[str, Any]
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"version": "2025.07", "buildDate": "2025-07-29", "buildNumber": 1}
                    ]
                },
                "status": 200,
            },
        )

        async with AsyncReferenceService(**ref_svc_kwargs) as svc:
            result = await svc.get_version()

        assert isinstance(result, Version)
        assert result.version == "2025.07"
