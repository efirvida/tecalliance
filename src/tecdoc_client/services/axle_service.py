"""Axle service — axle by IDs, brake sizes, key numbers, criteria search."""

from __future__ import annotations

from typing import Any

from tecdoc_client.enums import FavoredList, LinkageTargetType
from tecdoc_client.models.vehicle import (
    AxleBrakeSize,
    AxleDetails,
    AxleKeyNumber,
)
from tecdoc_client.services.base import AsyncBaseService, BaseService
from tecdoc_client.utils import build_array_param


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


def _optional_bool_param(
    params: dict[str, Any],
    key: str,
    *,
    value: bool | None,
) -> None:
    """Set a camelCase key in *params* when *value* is not ``None``."""
    if value is not None:
        params[key] = value


def _set_favoured_list(
    params: dict[str, Any],
    favoured_list: FavoredList | None,
) -> None:
    """Add ``favouredList`` to *params* when not ``None``."""
    if favoured_list is not None:
        params["favouredList"] = favoured_list.value


class AxleService(BaseService):
    """Synchronous service for TecdocToCat axle operations."""

    # ------------------------------------------------------------------
    # getAxleByIds2
    # ------------------------------------------------------------------

    def get_axle_by_ids(
        self,
        axle_ids: list[int],
        *,
        linkage_target_type: LinkageTargetType = LinkageTargetType.AXLE,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
    ) -> list[AxleDetails]:
        """Get full axle details by ``axle_id`` list.

        The ``axle_ids`` list is automatically wrapped in
        ``{"array": [...]}`` as required by the API.

        Args:
            axle_ids: List of axle IDs to fetch details for.
            linkage_target_type: Target type filter (default: Axle).
            favoured_list: Optional favored-list filter.
            country: Optional country override.

        Returns:
            List of :class:`AxleDetails` models.
        """
        params: dict[str, Any] = {
            "axleIds": build_array_param(axle_ids),
            "linkageTargetType": linkage_target_type.value,
        }
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        result = self._request("getAxleByIds2", params)
        return self._map_results(result, AxleDetails)

    # ------------------------------------------------------------------
    # getAxleBrakeSizes
    # ------------------------------------------------------------------

    def get_axle_brake_sizes(
        self,
        axle_id: int,
        *,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
    ) -> list[AxleBrakeSize]:
        """Get brake sizes associated with an axle.

        Args:
            axle_id: Axle ID to query brake sizes for.
            favoured_list: Optional favored-list filter.
            country: Optional country override.

        Returns:
            List of :class:`AxleBrakeSize` models.
        """
        params: dict[str, Any] = {"axleId": axle_id}
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        result = self._request("getAxleBrakeSizes", params)
        return self._map_results(result, AxleBrakeSize)

    # ------------------------------------------------------------------
    # getAxleKeyNumbers
    # ------------------------------------------------------------------

    def get_axle_key_numbers(
        self,
        *,
        manu_id: int | None = None,
        model_id: int | None = None,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
    ) -> list[AxleKeyNumber]:
        """Get axle key numbers, optionally filtered by manufacturer/model.

        Args:
            manu_id: Optional manufacturer ID filter.
            model_id: Optional model ID filter.
            favoured_list: Optional favored-list filter.
            country: Optional country override.

        Returns:
            List of :class:`AxleKeyNumber` models.
        """
        params: dict[str, Any] = {}
        _optional_int_param(params, "manuId", manu_id)
        _optional_int_param(params, "modelId", model_id)
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        result = self._request("getAxleKeyNumbers", params)
        return self._map_results(result, AxleKeyNumber)

    # ------------------------------------------------------------------
    # getAxleIdByKeyNumber
    # ------------------------------------------------------------------

    def get_axle_id_by_key_number(
        self,
        key_number: str,
        *,
        manu_id: int | None = None,
        model_id: int | None = None,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
    ) -> list[dict[str, Any]]:
        """Find axle IDs matching a key number.

        Args:
            key_number: The axle key number string to search for.
            manu_id: Optional manufacturer ID filter.
            model_id: Optional model ID filter.
            favoured_list: Optional favored-list filter.
            country: Optional country override.

        Returns:
            List of raw dicts with axle ID matches.
        """
        params: dict[str, Any] = {"axleKeyNumber": key_number}
        _optional_int_param(params, "manuId", manu_id)
        _optional_int_param(params, "modelId", model_id)
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        return self._request("getAxleIdByKeyNumber", params)

    # ------------------------------------------------------------------
    # getAxleIdByTypeManCriteria3
    # ------------------------------------------------------------------

    def get_axle_id_by_type_man_criteria(
        self,
        manu_id: int,
        model_id: int,
        *,
        car_type: LinkageTargetType | None = None,
        year_of_construction: int | None = None,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
        country_group_flag: bool | None = None,
    ) -> list[dict[str, Any]]:
        """Find axle IDs by vehicle type/manufacturer criteria.

        Args:
            manu_id: Manufacturer ID.
            model_id: Model ID.
            car_type: Optional vehicle type filter.
            year_of_construction: Optional year filter.
            favoured_list: Optional favored-list filter.
            country: Optional country override.
            country_group_flag: Optional country-group flag.

        Returns:
            List of raw dicts with axle ID matches.
        """
        params: dict[str, Any] = {
            "manuId": manu_id,
            "modelId": model_id,
        }
        if car_type is not None:
            params["carType"] = car_type.value
        _optional_int_param(params, "yearOfConstruction", year_of_construction)
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        _optional_bool_param(params, "countryGroupFlag", value=country_group_flag)
        return self._request("getAxleIdByTypeManCriteria3", params)


class AsyncAxleService(AsyncBaseService):
    """Asynchronous service for TecdocToCat axle operations."""

    # ------------------------------------------------------------------
    # getAxleByIds2
    # ------------------------------------------------------------------

    async def get_axle_by_ids(
        self,
        axle_ids: list[int],
        *,
        linkage_target_type: LinkageTargetType = LinkageTargetType.AXLE,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
    ) -> list[AxleDetails]:
        """Get full axle details by ``axle_id`` list (async).

        The ``axle_ids`` list is automatically wrapped in
        ``{"array": [...]}`` as required by the API.

        Args:
            axle_ids: List of axle IDs to fetch details for.
            linkage_target_type: Target type filter (default: Axle).
            favoured_list: Optional favored-list filter.
            country: Optional country override.

        Returns:
            List of :class:`AxleDetails` models.
        """
        params: dict[str, Any] = {
            "axleIds": build_array_param(axle_ids),
            "linkageTargetType": linkage_target_type.value,
        }
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        result = await self._request("getAxleByIds2", params)
        return self._map_results(result, AxleDetails)

    # ------------------------------------------------------------------
    # getAxleBrakeSizes
    # ------------------------------------------------------------------

    async def get_axle_brake_sizes(
        self,
        axle_id: int,
        *,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
    ) -> list[AxleBrakeSize]:
        """Get brake sizes associated with an axle (async).

        Args:
            axle_id: Axle ID to query brake sizes for.
            favoured_list: Optional favored-list filter.
            country: Optional country override.

        Returns:
            List of :class:`AxleBrakeSize` models.
        """
        params: dict[str, Any] = {"axleId": axle_id}
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        result = await self._request("getAxleBrakeSizes", params)
        return self._map_results(result, AxleBrakeSize)

    # ------------------------------------------------------------------
    # getAxleKeyNumbers
    # ------------------------------------------------------------------

    async def get_axle_key_numbers(
        self,
        *,
        manu_id: int | None = None,
        model_id: int | None = None,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
    ) -> list[AxleKeyNumber]:
        """Get axle key numbers, optionally filtered by manufacturer/model (async).

        Args:
            manu_id: Optional manufacturer ID filter.
            model_id: Optional model ID filter.
            favoured_list: Optional favored-list filter.
            country: Optional country override.

        Returns:
            List of :class:`AxleKeyNumber` models.
        """
        params: dict[str, Any] = {}
        _optional_int_param(params, "manuId", manu_id)
        _optional_int_param(params, "modelId", model_id)
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        result = await self._request("getAxleKeyNumbers", params)
        return self._map_results(result, AxleKeyNumber)

    # ------------------------------------------------------------------
    # getAxleIdByKeyNumber
    # ------------------------------------------------------------------

    async def get_axle_id_by_key_number(
        self,
        key_number: str,
        *,
        manu_id: int | None = None,
        model_id: int | None = None,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
    ) -> list[dict[str, Any]]:
        """Find axle IDs matching a key number (async).

        Args:
            key_number: The axle key number string to search for.
            manu_id: Optional manufacturer ID filter.
            model_id: Optional model ID filter.
            favoured_list: Optional favored-list filter.
            country: Optional country override.

        Returns:
            List of raw dicts with axle ID matches.
        """
        params: dict[str, Any] = {"axleKeyNumber": key_number}
        _optional_int_param(params, "manuId", manu_id)
        _optional_int_param(params, "modelId", model_id)
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        return await self._request("getAxleIdByKeyNumber", params)

    # ------------------------------------------------------------------
    # getAxleIdByTypeManCriteria3
    # ------------------------------------------------------------------

    async def get_axle_id_by_type_man_criteria(
        self,
        manu_id: int,
        model_id: int,
        *,
        car_type: LinkageTargetType | None = None,
        year_of_construction: int | None = None,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
        country_group_flag: bool | None = None,
    ) -> list[dict[str, Any]]:
        """Find axle IDs by vehicle type/manufacturer criteria (async).

        Args:
            manu_id: Manufacturer ID.
            model_id: Model ID.
            car_type: Optional vehicle type filter.
            year_of_construction: Optional year filter.
            favoured_list: Optional favored-list filter.
            country: Optional country override.
            country_group_flag: Optional country-group flag.

        Returns:
            List of raw dicts with axle ID matches.
        """
        params: dict[str, Any] = {
            "manuId": manu_id,
            "modelId": model_id,
        }
        if car_type is not None:
            params["carType"] = car_type.value
        _optional_int_param(params, "yearOfConstruction", year_of_construction)
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        _optional_bool_param(params, "countryGroupFlag", value=country_group_flag)
        return await self._request("getAxleIdByTypeManCriteria3", params)
