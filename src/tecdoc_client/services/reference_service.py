"""Reference data service — manufacturers, model series, brands, languages, countries, version."""

from __future__ import annotations

from typing import Any

from tecdoc_client.enums import CountryGroupFlag, FavoredList, LinkageTargetType
from tecdoc_client.models.reference import (
    Brand,
    Country,
    Language,
    Manufacturer,
    ModelSeries,
    Version,
)
from tecdoc_client.services.base import AsyncBaseService, BaseService


def _build_optional_params(
    *,
    favoured_list: FavoredList | None = None,
    linking_target_type: LinkageTargetType | None = None,
    country: str | None = None,
    country_group_flag: CountryGroupFlag | None = None,
) -> dict[str, Any]:
    """Build optional filter parameters shared across reference data methods."""
    params: dict[str, Any] = {}
    if favoured_list is not None:
        params["favouredList"] = favoured_list.value
    if linking_target_type is not None:
        params["linkingTargetType"] = linking_target_type.value
    if country is not None:
        params["country"] = country
    if country_group_flag is not None:
        params["countryGroupFlag"] = country_group_flag.value
    return params


class ReferenceService(BaseService):
    """Synchronous service for TecdocToCat reference data operations."""

    def get_manufacturers(
        self,
        favoured_list: FavoredList | None = None,
        linking_target_type: LinkageTargetType | None = None,
        country: str | None = None,
        country_group_flag: CountryGroupFlag | None = None,
    ) -> list[Manufacturer]:
        """Fetch all manufacturers, optionally filtered by market.

        Args:
            favoured_list: Optional favored-list filter.
            linking_target_type: Optional linkage target type filter.
            country: Optional country override (defaults to constructor value).
            country_group_flag: Optional country group flag filter.

        Returns:
            List of Manufacturer models.
        """
        params = _build_optional_params(
            favoured_list=favoured_list,
            linking_target_type=linking_target_type,
            country=country,
            country_group_flag=country_group_flag,
        )
        result = self._request("getManufacturers", params)
        return self._map_results(result, Manufacturer)

    def get_model_series(
        self,
        manu_id: int,
        favoured_list: FavoredList | None = None,
        linking_target_type: LinkageTargetType | None = None,
        country: str | None = None,
        country_group_flag: CountryGroupFlag | None = None,
    ) -> list[ModelSeries]:
        """Fetch model series for a given manufacturer.

        Args:
            manu_id: Manufacturer ID (e.g. 14 for BMW).
            favoured_list: Optional favored-list filter.
            linking_target_type: Optional linkage target type filter.
            country: Optional country override.
            country_group_flag: Optional country group flag filter.

        Returns:
            List of ModelSeries models.
        """
        params: dict[str, Any] = {"manuId": manu_id}
        params.update(
            _build_optional_params(
                favoured_list=favoured_list,
                linking_target_type=linking_target_type,
                country=country,
                country_group_flag=country_group_flag,
            ),
        )
        result = self._request("getModelSeries", params)
        return self._map_results(result, ModelSeries)

    def get_brands(
        self,
        country: str | None = None,
    ) -> list[Brand]:
        """Fetch all brands, optionally filtered by country.

        Args:
            country: Optional country override.

        Returns:
            List of Brand models.
        """
        params = _build_optional_params(country=country)
        result = self._request("getBrands", params)
        return self._map_results(result, Brand)

    def get_languages(self) -> list[Language]:
        """Fetch all supported languages.

        Returns:
            List of Language models.
        """
        result = self._request("getLanguages")
        return self._map_results(result, Language)

    def get_countries(
        self,
        country_group_flag: CountryGroupFlag | None = None,
    ) -> list[Country]:
        """Fetch all countries, optionally filtered by group.

        Args:
            country_group_flag: Optional country group flag filter.

        Returns:
            List of Country models.
        """
        params = _build_optional_params(country_group_flag=country_group_flag)
        result = self._request("getCountries", params)
        return self._map_results(result, Country)

    def get_version(self) -> Version:
        """Fetch API version information.

        Returns:
            Version model with build info.
        """
        result = self._request("getVersion")
        version_list: list[Version] = self._map_results(result, Version)
        return version_list[0] if version_list else Version(
                version=None, buildDate=None, buildNumber=None,
            )


class AsyncReferenceService(AsyncBaseService):
    """Asynchronous service for TecdocToCat reference data operations."""

    async def get_manufacturers(
        self,
        favoured_list: FavoredList | None = None,
        linking_target_type: LinkageTargetType | None = None,
        country: str | None = None,
        country_group_flag: CountryGroupFlag | None = None,
    ) -> list[Manufacturer]:
        """Fetch all manufacturers, optionally filtered by market.

        Args:
            favoured_list: Optional favored-list filter.
            linking_target_type: Optional linkage target type filter.
            country: Optional country override.
            country_group_flag: Optional country group flag filter.

        Returns:
            List of Manufacturer models.
        """
        params = _build_optional_params(
            favoured_list=favoured_list,
            linking_target_type=linking_target_type,
            country=country,
            country_group_flag=country_group_flag,
        )
        result = await self._request("getManufacturers", params)
        return self._map_results(result, Manufacturer)

    async def get_model_series(
        self,
        manu_id: int,
        favoured_list: FavoredList | None = None,
        linking_target_type: LinkageTargetType | None = None,
        country: str | None = None,
        country_group_flag: CountryGroupFlag | None = None,
    ) -> list[ModelSeries]:
        """Fetch model series for a given manufacturer.

        Args:
            manu_id: Manufacturer ID.
            favoured_list: Optional favored-list filter.
            linking_target_type: Optional linkage target type filter.
            country: Optional country override.
            country_group_flag: Optional country group flag filter.

        Returns:
            List of ModelSeries models.
        """
        params: dict[str, Any] = {"manuId": manu_id}
        params.update(
            _build_optional_params(
                favoured_list=favoured_list,
                linking_target_type=linking_target_type,
                country=country,
                country_group_flag=country_group_flag,
            ),
        )
        result = await self._request("getModelSeries", params)
        return self._map_results(result, ModelSeries)

    async def get_brands(
        self,
        country: str | None = None,
    ) -> list[Brand]:
        """Fetch all brands, optionally filtered by country.

        Args:
            country: Optional country override.

        Returns:
            List of Brand models.
        """
        params = _build_optional_params(country=country)
        result = await self._request("getBrands", params)
        return self._map_results(result, Brand)

    async def get_languages(self) -> list[Language]:
        """Fetch all supported languages.

        Returns:
            List of Language models.
        """
        result = await self._request("getLanguages")
        return self._map_results(result, Language)

    async def get_countries(
        self,
        country_group_flag: CountryGroupFlag | None = None,
    ) -> list[Country]:
        """Fetch all countries, optionally filtered by group.

        Args:
            country_group_flag: Optional country group flag filter.

        Returns:
            List of Country models.
        """
        params = _build_optional_params(country_group_flag=country_group_flag)
        result = await self._request("getCountries", params)
        return self._map_results(result, Country)

    async def get_version(self) -> Version:
        """Fetch API version information.

        Returns:
            Version model with build info.
        """
        result = await self._request("getVersion")
        version_list: list[Version] = self._map_results(result, Version)
        return version_list[0] if version_list else Version(
                version=None, buildDate=None, buildNumber=None,
            )
