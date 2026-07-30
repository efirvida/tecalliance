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


def _optional_int_param(
    params: dict[str, Any],
    key: str,
    value: int | None,
) -> None:
    """Set a camelCase key in *params* when *value* is not ``None``."""
    if value is not None:
        params[key] = value


def _optional_str_param(
    params: dict[str, Any],
    key: str,
    value: str | None,
) -> None:
    """Set a camelCase key in *params* when *value* is not ``None``."""
    if value is not None:
        params[key] = value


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

    # ------------------------------------------------------------------
    # getVendorIds2
    # ------------------------------------------------------------------

    def get_vendor_ids(
        self,
        search_pattern: str,
        *,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        country: str | None = None,
    ) -> list[dict[str, Any]]:
        """Search for vendor/manufacturer IDs by name pattern.

        Args:
            search_pattern: Search string for vendor name.
            linking_target_type: Linkage target type filter.
            country: Optional country override.

        Returns:
            List of raw dicts with vendor ID matches.
        """
        params: dict[str, Any] = {
            "searchPattern": search_pattern,
            "linkingTargetType": linking_target_type.value,
        }
        _optional_str_param(params, "country", country)
        return self._request("getVendorIds2", params)

    # ------------------------------------------------------------------
    # getMarkById
    # ------------------------------------------------------------------

    def get_mark_by_id(
        self,
        mark_id: int,
    ) -> list[dict[str, Any]]:
        """Get mark/master data by ID.

        Args:
            mark_id: The mark/master data ID.

        Returns:
            List of raw dicts with mark information.
        """
        params: dict[str, Any] = {"markId": mark_id}
        return self._request("getMarkById", params)

    # ------------------------------------------------------------------
    # getLinkedBrands (reference context)
    # ------------------------------------------------------------------

    def get_linked_brands(
        self,
        *,
        linking_target_id: int | None = None,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        country: str | None = None,
    ) -> list[Brand]:
        """Get brands linked to a linkage target.

        Args:
            linking_target_id: Optional linking target ID filter.
            linking_target_type: Linkage target type filter.
            country: Optional country override.

        Returns:
            List of :class:`Brand` models.
        """
        params: dict[str, Any] = {
            "linkingTargetType": linking_target_type.value,
        }
        _optional_int_param(params, "linkingTargetId", linking_target_id)
        _optional_str_param(params, "country", country)
        result = self._request("getLinkedBrands", params)
        return self._map_results(result, Brand)

    # ------------------------------------------------------------------
    # getAmBrands
    # ------------------------------------------------------------------

    def get_am_brands(
        self,
        *,
        country: str | None = None,
    ) -> list[dict[str, Any]]:
        """Get aftermarket (AM) brands.

        Args:
            country: Optional country override.

        Returns:
            List of raw dicts with AM brand information.
        """
        params: dict[str, Any] = {}
        _optional_str_param(params, "country", country)
        return self._request("getAmBrands", params)

    # ------------------------------------------------------------------
    # getAmBrandAddress
    # ------------------------------------------------------------------

    def get_am_brand_address(
        self,
        brand_no: int,
        *,
        country: str | None = None,
    ) -> list[dict[str, Any]]:
        """Get aftermarket brand address by brand number.

        Args:
            brand_no: The aftermarket brand number.
            country: Optional country override.

        Returns:
            List of raw dicts with brand address information.
        """
        params: dict[str, Any] = {"brandNo": brand_no}
        _optional_str_param(params, "country", country)
        return self._request("getAmBrandAddress", params)

    def get_version(self) -> Version:
        """Fetch API version information.

        Returns:
            Version model with build info.
        """
        result = self._request("getVersion")
        version_list: list[Version] = self._map_results(result, Version)
        return (
            version_list[0]
            if version_list
            else Version(
                version=None,
                buildDate=None,
                buildNumber=None,
            )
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

    # ------------------------------------------------------------------
    # getVendorIds2
    # ------------------------------------------------------------------

    async def get_vendor_ids(
        self,
        search_pattern: str,
        *,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        country: str | None = None,
    ) -> list[dict[str, Any]]:
        """Search for vendor/manufacturer IDs by name pattern (async)."""
        params: dict[str, Any] = {
            "searchPattern": search_pattern,
            "linkingTargetType": linking_target_type.value,
        }
        _optional_str_param(params, "country", country)
        return await self._request("getVendorIds2", params)

    # ------------------------------------------------------------------
    # getMarkById
    # ------------------------------------------------------------------

    async def get_mark_by_id(
        self,
        mark_id: int,
    ) -> list[dict[str, Any]]:
        """Get mark/master data by ID (async)."""
        params: dict[str, Any] = {"markId": mark_id}
        return await self._request("getMarkById", params)

    # ------------------------------------------------------------------
    # getLinkedBrands (reference context)
    # ------------------------------------------------------------------

    async def get_linked_brands(
        self,
        *,
        linking_target_id: int | None = None,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        country: str | None = None,
    ) -> list[Brand]:
        """Get brands linked to a linkage target (async)."""
        params: dict[str, Any] = {
            "linkingTargetType": linking_target_type.value,
        }
        _optional_int_param(params, "linkingTargetId", linking_target_id)
        _optional_str_param(params, "country", country)
        result = await self._request("getLinkedBrands", params)
        return self._map_results(result, Brand)

    # ------------------------------------------------------------------
    # getAmBrands
    # ------------------------------------------------------------------

    async def get_am_brands(
        self,
        *,
        country: str | None = None,
    ) -> list[dict[str, Any]]:
        """Get aftermarket (AM) brands (async)."""
        params: dict[str, Any] = {}
        _optional_str_param(params, "country", country)
        return await self._request("getAmBrands", params)

    # ------------------------------------------------------------------
    # getAmBrandAddress
    # ------------------------------------------------------------------

    async def get_am_brand_address(
        self,
        brand_no: int,
        *,
        country: str | None = None,
    ) -> list[dict[str, Any]]:
        """Get aftermarket brand address by brand number (async)."""
        params: dict[str, Any] = {"brandNo": brand_no}
        _optional_str_param(params, "country", country)
        return await self._request("getAmBrandAddress", params)

    async def get_version(self) -> Version:
        """Fetch API version information.

        Returns:
            Version model with build info.
        """
        result = await self._request("getVersion")
        version_list: list[Version] = self._map_results(result, Version)
        return (
            version_list[0]
            if version_list
            else Version(
                version=None,
                buildDate=None,
                buildNumber=None,
            )
        )
