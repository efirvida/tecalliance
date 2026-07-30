"""Vehicle search service — linkage targets, criteria search, vehicle by IDs."""

from __future__ import annotations

from typing import Any

from tecdoc_client.enums import FavoredList, LinkageTargetType
from tecdoc_client.models.article import ArticleRecord, ArticleSearchResult
from tecdoc_client.models.vehicle import (
    LinkageTargetDetails,
    LinkageTargetResult,
    VehicleSearchCriteria,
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
    """Add ``favouredList`` to *params* when not ``None``.

    ``FavoredList.ALL`` has value ``None`` and is sent as JSON ``null``.
    """
    if favoured_list is not None:
        params["favouredList"] = favoured_list.value


class VehicleService(BaseService):
    """Synchronous service for TecdocToCat vehicle search operations."""

    # ------------------------------------------------------------------
    # getLinkageTargets
    # ------------------------------------------------------------------

    def get_linkage_targets(
        self,
        *,
        linkage_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        search_term: str | None = None,
        manu_id: int | None = None,
        model_id: int | None = None,
        car_id: int | None = None,
        linkage_target_id: int | None = None,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
        country_group_flag: bool | None = None,
        page: int | None = None,
        per_page: int | None = None,
    ) -> LinkageTargetResult:
        """Search linkage targets (vehicles, engines, axles, etc.).

        This is a universal entry point — response fields vary by
        ``linkage_target_type``.  All variants are handled by
        :class:`LinkageTargetDetails` via ``Optional`` fields.

        Args:
            linkage_target_type: Target type filter (default: PC/LCV).
            search_term: Optional text-based search term.
            manu_id: Optional manufacturer ID filter.
            model_id: Optional model ID filter.
            car_id: Optional vehicle ID filter.
            linkage_target_id: Optional linkage-target ID filter.
            favoured_list: Optional favored-list filter.
            country: Optional country override.
            country_group_flag: Optional country-group flag.
            page: Optional page number for paginated results.
            per_page: Optional results per page.

        Returns:
            :class:`LinkageTargetResult` with items and optional pagination metadata.
        """
        params: dict[str, Any] = {
            "linkageTargetType": linkage_target_type.value,
        }
        _optional_str_param(params, "searchTerm", search_term)
        _optional_int_param(params, "manuId", manu_id)
        _optional_int_param(params, "modelId", model_id)
        _optional_int_param(params, "carId", car_id)
        _optional_int_param(params, "linkageTargetId", linkage_target_id)
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        _optional_bool_param(params, "countryGroupFlag", value=country_group_flag)
        _optional_int_param(params, "page", page)
        _optional_int_param(params, "perPage", per_page)
        raw_items, raw_response = self._request_raw("getLinkageTargets", params)
        return LinkageTargetResult(
            items=[LinkageTargetDetails(**item) for item in raw_items],
            totalMatchingArticles=raw_response.get("totalMatchingArticles"),
            maxAllowedPage=raw_response.get("maxAllowedPage"),
        )

    # ------------------------------------------------------------------
    # getVehicleIdsByCriteria
    # ------------------------------------------------------------------

    def get_vehicle_ids_by_criteria(
        self,
        *,
        manu_id: int | None = None,
        mod_id: int | None = None,
        model_description: str | None = None,
        car_type: LinkageTargetType | None = None,
        year_of_construction: int | None = None,
        fuel_type_id: int | None = None,
        cylinder_capacity_from: int | None = None,
        cylinder_capacity_to: int | None = None,
        power_hp_from: int | None = None,
        power_hp_to: int | None = None,
        power_hp_type: bool | None = None,
        favoured_list: FavoredList | None = None,
        country_group_flag: bool | None = None,
    ) -> list[VehicleSearchCriteria]:
        """Search vehicles by technical criteria.

        Returns summary data per match.  For full details, pass the
        resulting ``car_id`` values to :meth:`get_vehicle_by_ids`.

        Args:
            manu_id: Manufacturer ID filter.
            mod_id: Model ID filter.
            model_description: Model description text filter.
            car_type: Linkage target type filter.
            year_of_construction: Year filter.
            fuel_type_id: Fuel type ID filter.
            cylinder_capacity_from: Min cylinder capacity (cc).
            cylinder_capacity_to: Max cylinder capacity (cc).
            power_hp_from: Min power (HP).
            power_hp_to: Max power (HP).
            power_hp_type: Power type flag.
            favoured_list: Optional favored-list filter.
            country_group_flag: Optional country-group flag.

        Returns:
            List of :class:`VehicleSearchCriteria` models.
        """
        params: dict[str, Any] = {}
        _optional_int_param(params, "manuId", manu_id)
        _optional_int_param(params, "modId", mod_id)
        _optional_str_param(params, "modelDescription", model_description)
        if car_type is not None:
            params["carType"] = car_type.value
        _optional_int_param(params, "yearOfConstruction", year_of_construction)
        _optional_int_param(params, "fuelTypeId", fuel_type_id)
        _optional_int_param(
            params,
            "cylinderCapacityFrom",
            cylinder_capacity_from,
        )
        _optional_int_param(
            params,
            "cylinderCapacityTo",
            cylinder_capacity_to,
        )
        _optional_int_param(params, "powerHpFrom", power_hp_from)
        _optional_int_param(params, "powerHpTo", power_hp_to)
        _optional_bool_param(params, "powerHpType", value=power_hp_type)
        _set_favoured_list(params, favoured_list)
        _optional_bool_param(params, "countryGroupFlag", value=country_group_flag)
        result = self._request("getVehicleIdsByCriteria", params)
        return self._map_results(result, VehicleSearchCriteria)

    # ------------------------------------------------------------------
    # getVehicleByIds3
    # ------------------------------------------------------------------

    def get_vehicle_by_ids(
        self,
        car_ids: list[int],
        *,
        linkage_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
        countries_car_selection: str | None = None,
    ) -> list[LinkageTargetDetails]:
        """Get full vehicle details by ``car_id`` list.

        The ``car_ids`` list is automatically wrapped in
        ``{"array": [...]}`` as required by the API.

        Args:
            car_ids: List of vehicle IDs to fetch details for.
            linkage_target_type: Target type filter (default: PC/LCV).
            favoured_list: Optional favored-list filter.
            country: Optional country override.
            countries_car_selection: Optional countries-car-selection.

        Returns:
            List of :class:`LinkageTargetDetails` models.
        """
        params: dict[str, Any] = {
            "carIds": build_array_param(car_ids),
            "linkageTargetType": linkage_target_type.value,
        }
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        _optional_str_param(
            params,
            "countriesCarSelection",
            countries_car_selection,
        )
        result = self._request("getVehicleByIds3", params)
        return self._map_results(result, LinkageTargetDetails)

    # ------------------------------------------------------------------
    # getOEArticlesByVIN
    # ------------------------------------------------------------------

    def get_oe_articles_by_vin(
        self,
        vin: str,
        *,
        country: str | None = None,
        page: int | None = None,
        per_page: int | None = None,
    ) -> ArticleSearchResult:
        """Get OE articles linked to a decoded VIN.

        Args:
            vin: The vehicle identification number (17 chars, uppercase).
            country: Optional country override.
            page: Optional page number for paginated results.
            per_page: Optional results per page.

        Returns:
            :class:`ArticleSearchResult` with article records and pagination metadata.
        """

        params: dict[str, Any] = {"vin": vin}
        _optional_str_param(params, "country", country)
        _optional_int_param(params, "page", page)
        _optional_int_param(params, "perPage", per_page)
        raw_items, raw_response = self._request_raw("getOEArticlesByVIN", params)
        return ArticleSearchResult(
            articles=[ArticleRecord(**item) for item in raw_items],
            totalMatchingArticles=raw_response.get("totalMatchingArticles"),
            maxAllowedPage=raw_response.get("maxAllowedPage"),
        )

    # ------------------------------------------------------------------
    # getVehiclesByVIN
    # ------------------------------------------------------------------

    def get_vehicles_by_vin(
        self,
        vin: str,
        *,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
        country_group_flag: bool | None = None,
    ) -> list[LinkageTargetDetails]:
        """Get vehicle list decoded from a VIN.

        Args:
            vin: The vehicle identification number (17 chars, uppercase).
            favoured_list: Optional favored-list filter.
            country: Optional country override.
            country_group_flag: Optional country-group flag.

        Returns:
            List of :class:`LinkageTargetDetails` models.
        """
        params: dict[str, Any] = {"vin": vin}
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        _optional_bool_param(params, "countryGroupFlag", value=country_group_flag)
        result = self._request("getVehiclesByVIN", params)
        return self._map_results(result, LinkageTargetDetails)

    # ------------------------------------------------------------------
    # getVehicleIdsByKTypeNumber
    # ------------------------------------------------------------------

    def get_vehicle_ids_by_k_type(
        self,
        k_type_number: int,
        *,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
        country_group_flag: bool | None = None,
    ) -> list[LinkageTargetDetails]:
        """Get vehicle IDs by K-Type number.

        Args:
            k_type_number: The K-Type (HSN/TSN) number.
            favoured_list: Optional favored-list filter.
            country: Optional country override.
            country_group_flag: Optional country-group flag.

        Returns:
            List of :class:`LinkageTargetDetails` models.
        """
        params: dict[str, Any] = {"kTypeNumber": k_type_number}
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        _optional_bool_param(params, "countryGroupFlag", value=country_group_flag)
        result = self._request("getVehicleIdsByKTypeNumber", params)
        return self._map_results(result, LinkageTargetDetails)

    # ------------------------------------------------------------------
    # getVehicleIdsByMotor2
    # ------------------------------------------------------------------

    def get_vehicle_ids_by_motor(
        self,
        motor_id: int,
        *,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
    ) -> list[LinkageTargetDetails]:
        """Get vehicle IDs that use a specific motor/engine.

        Args:
            motor_id: The motor/engine ID.
            favoured_list: Optional favored-list filter.
            country: Optional country override.

        Returns:
            List of :class:`LinkageTargetDetails` models.
        """
        params: dict[str, Any] = {"motorId": motor_id}
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        result = self._request("getVehicleIdsByMotor2", params)
        return self._map_results(result, LinkageTargetDetails)

    # ------------------------------------------------------------------
    # getVehicleIdsByMark
    # ------------------------------------------------------------------

    def get_vehicle_ids_by_mark(
        self,
        mark_id: int,
        *,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
    ) -> list[LinkageTargetDetails]:
        """Get vehicle IDs by mark/master data ID.

        Args:
            mark_id: The mark/master data ID.
            favoured_list: Optional favored-list filter.
            country: Optional country override.

        Returns:
            List of :class:`LinkageTargetDetails` models.
        """
        params: dict[str, Any] = {"markId": mark_id}
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        result = self._request("getVehicleIdsByMark", params)
        return self._map_results(result, LinkageTargetDetails)

    # ------------------------------------------------------------------
    # getVehicleIdsByVendorId2
    # ------------------------------------------------------------------

    def get_vehicle_ids_by_vendor(
        self,
        vendor_id: int,
        *,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
    ) -> list[LinkageTargetDetails]:
        """Get vehicle IDs by vendor/manufacturer ID.

        Args:
            vendor_id: The vendor/manufacturer ID.
            favoured_list: Optional favored-list filter.
            country: Optional country override.

        Returns:
            List of :class:`LinkageTargetDetails` models.
        """
        params: dict[str, Any] = {"vendorId": vendor_id}
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        result = self._request("getVehicleIdsByVendorId2", params)
        return self._map_results(result, LinkageTargetDetails)

    # ------------------------------------------------------------------
    # getVehicleByIds4
    # ------------------------------------------------------------------

    def get_vehicle_by_ids4(
        self,
        car_ids: list[int],
        *,
        linkage_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
        countries_car_selection: str | None = None,
    ) -> list[LinkageTargetDetails]:
        """Get full vehicle details by ``car_id`` list via v4 endpoint.

        The ``car_ids`` list is automatically wrapped in
        ``{"array": [...]}`` as required by the API.

        Args:
            car_ids: List of vehicle IDs to fetch details for.
            linkage_target_type: Target type filter (default: PC/LCV).
            favoured_list: Optional favored-list filter.
            country: Optional country override.
            countries_car_selection: Optional countries-car-selection.

        Returns:
            List of :class:`LinkageTargetDetails` models.
        """
        params: dict[str, Any] = {
            "carIds": build_array_param(car_ids),
            "linkageTargetType": linkage_target_type.value,
        }
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        _optional_str_param(
            params,
            "countriesCarSelection",
            countries_car_selection,
        )
        result = self._request("getVehicleByIds4", params)
        return self._map_results(result, LinkageTargetDetails)

    # ------------------------------------------------------------------
    # getVehiclesByKeyNumberPlates
    # ------------------------------------------------------------------

    def get_vehicles_by_key_number_plates(
        self,
        key_system_number: int,
        key_system_type: str,
        *,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
        country_group_flag: bool | None = None,
    ) -> list[LinkageTargetDetails]:
        """Get vehicles by key system number and type plates.

        Args:
            key_system_number: The key system number.
            key_system_type: The key system type (e.g. ``"K"``).
            favoured_list: Optional favored-list filter.
            country: Optional country override.
            country_group_flag: Optional country-group flag.

        Returns:
            List of :class:`LinkageTargetDetails` models.
        """
        params: dict[str, Any] = {
            "keySystemNumber": key_system_number,
            "keySystemType": key_system_type,
        }
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        _optional_bool_param(params, "countryGroupFlag", value=country_group_flag)
        result = self._request("getVehiclesByKeyNumberPlates", params)
        return self._map_results(result, LinkageTargetDetails)


class AsyncVehicleService(AsyncBaseService):
    """Asynchronous service for TecdocToCat vehicle search operations."""

    # ------------------------------------------------------------------
    # getLinkageTargets
    # ------------------------------------------------------------------

    async def get_linkage_targets(
        self,
        *,
        linkage_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        search_term: str | None = None,
        manu_id: int | None = None,
        model_id: int | None = None,
        car_id: int | None = None,
        linkage_target_id: int | None = None,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
        country_group_flag: bool | None = None,
        page: int | None = None,
        per_page: int | None = None,
    ) -> LinkageTargetResult:
        """Search linkage targets (vehicles, engines, axles, etc.).

        Args:
            linkage_target_type: Target type filter (default: PC/LCV).
            search_term: Optional text-based search term.
            manu_id: Optional manufacturer ID filter.
            model_id: Optional model ID filter.
            car_id: Optional vehicle ID filter.
            linkage_target_id: Optional linkage-target ID filter.
            favoured_list: Optional favored-list filter.
            country: Optional country override.
            country_group_flag: Optional country-group flag.
            page: Optional page number for paginated results.
            per_page: Optional results per page.

        Returns:
            :class:`LinkageTargetResult` with items and optional pagination metadata.
        """
        params: dict[str, Any] = {
            "linkageTargetType": linkage_target_type.value,
        }
        _optional_str_param(params, "searchTerm", search_term)
        _optional_int_param(params, "manuId", manu_id)
        _optional_int_param(params, "modelId", model_id)
        _optional_int_param(params, "carId", car_id)
        _optional_int_param(params, "linkageTargetId", linkage_target_id)
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        _optional_bool_param(params, "countryGroupFlag", value=country_group_flag)
        _optional_int_param(params, "page", page)
        _optional_int_param(params, "perPage", per_page)
        raw_items, raw_response = await self._request_raw("getLinkageTargets", params)
        return LinkageTargetResult(
            items=[LinkageTargetDetails(**item) for item in raw_items],
            totalMatchingArticles=raw_response.get("totalMatchingArticles"),
            maxAllowedPage=raw_response.get("maxAllowedPage"),
        )

    # ------------------------------------------------------------------
    # getVehicleIdsByCriteria
    # ------------------------------------------------------------------

    async def get_vehicle_ids_by_criteria(
        self,
        *,
        manu_id: int | None = None,
        mod_id: int | None = None,
        model_description: str | None = None,
        car_type: LinkageTargetType | None = None,
        year_of_construction: int | None = None,
        fuel_type_id: int | None = None,
        cylinder_capacity_from: int | None = None,
        cylinder_capacity_to: int | None = None,
        power_hp_from: int | None = None,
        power_hp_to: int | None = None,
        power_hp_type: bool | None = None,
        favoured_list: FavoredList | None = None,
        country_group_flag: bool | None = None,
    ) -> list[VehicleSearchCriteria]:
        """Search vehicles by technical criteria.

        Args:
            manu_id: Manufacturer ID filter.
            mod_id: Model ID filter.
            model_description: Model description text filter.
            car_type: Linkage target type filter.
            year_of_construction: Year filter.
            fuel_type_id: Fuel type ID filter.
            cylinder_capacity_from: Min cylinder capacity (cc).
            cylinder_capacity_to: Max cylinder capacity (cc).
            power_hp_from: Min power (HP).
            power_hp_to: Max power (HP).
            power_hp_type: Power type flag.
            favoured_list: Optional favored-list filter.
            country_group_flag: Optional country-group flag.

        Returns:
            List of :class:`VehicleSearchCriteria` models.
        """
        params: dict[str, Any] = {}
        _optional_int_param(params, "manuId", manu_id)
        _optional_int_param(params, "modId", mod_id)
        _optional_str_param(params, "modelDescription", model_description)
        if car_type is not None:
            params["carType"] = car_type.value
        _optional_int_param(params, "yearOfConstruction", year_of_construction)
        _optional_int_param(params, "fuelTypeId", fuel_type_id)
        _optional_int_param(
            params,
            "cylinderCapacityFrom",
            cylinder_capacity_from,
        )
        _optional_int_param(
            params,
            "cylinderCapacityTo",
            cylinder_capacity_to,
        )
        _optional_int_param(params, "powerHpFrom", power_hp_from)
        _optional_int_param(params, "powerHpTo", power_hp_to)
        _optional_bool_param(params, "powerHpType", value=power_hp_type)
        _set_favoured_list(params, favoured_list)
        _optional_bool_param(params, "countryGroupFlag", value=country_group_flag)
        result = await self._request("getVehicleIdsByCriteria", params)
        return self._map_results(result, VehicleSearchCriteria)

    # ------------------------------------------------------------------
    # getVehicleByIds3
    # ------------------------------------------------------------------

    async def get_vehicle_by_ids(
        self,
        car_ids: list[int],
        *,
        linkage_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
        countries_car_selection: str | None = None,
    ) -> list[LinkageTargetDetails]:
        """Get full vehicle details by ``car_id`` list.

        The ``car_ids`` list is automatically wrapped in
        ``{"array": [...]}`` as required by the API.

        Args:
            car_ids: List of vehicle IDs to fetch details for.
            linkage_target_type: Target type filter (default: PC/LCV).
            favoured_list: Optional favored-list filter.
            country: Optional country override.
            countries_car_selection: Optional countries-car-selection.

        Returns:
            List of :class:`LinkageTargetDetails` models.
        """
        params: dict[str, Any] = {
            "carIds": build_array_param(car_ids),
            "linkageTargetType": linkage_target_type.value,
        }
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        _optional_str_param(
            params,
            "countriesCarSelection",
            countries_car_selection,
        )
        result = await self._request("getVehicleByIds3", params)
        return self._map_results(result, LinkageTargetDetails)

    # ------------------------------------------------------------------
    # getOEArticlesByVIN (async)
    # ------------------------------------------------------------------

    async def get_oe_articles_by_vin(
        self,
        vin: str,
        *,
        country: str | None = None,
        page: int | None = None,
        per_page: int | None = None,
    ) -> ArticleSearchResult:
        """Get OE articles linked to a decoded VIN (async).

        Args:
            vin: The vehicle identification number (17 chars, uppercase).
            country: Optional country override.
            page: Optional page number for paginated results.
            per_page: Optional results per page.

        Returns:
            :class:`ArticleSearchResult` with article records and pagination metadata.
        """
        params: dict[str, Any] = {"vin": vin}
        _optional_str_param(params, "country", country)
        _optional_int_param(params, "page", page)
        _optional_int_param(params, "perPage", per_page)
        raw_items, raw_response = await self._request_raw("getOEArticlesByVIN", params)
        return ArticleSearchResult(
            articles=[ArticleRecord(**item) for item in raw_items],
            totalMatchingArticles=raw_response.get("totalMatchingArticles"),
            maxAllowedPage=raw_response.get("maxAllowedPage"),
        )

    # ------------------------------------------------------------------
    # getVehiclesByVIN (async)
    # ------------------------------------------------------------------

    async def get_vehicles_by_vin(
        self,
        vin: str,
        *,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
        country_group_flag: bool | None = None,
    ) -> list[LinkageTargetDetails]:
        """Get vehicle list decoded from a VIN (async).

        Args:
            vin: The vehicle identification number (17 chars, uppercase).
            favoured_list: Optional favored-list filter.
            country: Optional country override.
            country_group_flag: Optional country-group flag.

        Returns:
            List of :class:`LinkageTargetDetails` models.
        """
        params: dict[str, Any] = {"vin": vin}
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        _optional_bool_param(params, "countryGroupFlag", value=country_group_flag)
        result = await self._request("getVehiclesByVIN", params)
        return self._map_results(result, LinkageTargetDetails)

    # ------------------------------------------------------------------
    # getVehicleIdsByKTypeNumber (async)
    # ------------------------------------------------------------------

    async def get_vehicle_ids_by_k_type(
        self,
        k_type_number: int,
        *,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
        country_group_flag: bool | None = None,
    ) -> list[LinkageTargetDetails]:
        """Get vehicle IDs by K-Type number (async).

        Args:
            k_type_number: The K-Type (HSN/TSN) number.
            favoured_list: Optional favored-list filter.
            country: Optional country override.
            country_group_flag: Optional country-group flag.

        Returns:
            List of :class:`LinkageTargetDetails` models.
        """
        params: dict[str, Any] = {"kTypeNumber": k_type_number}
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        _optional_bool_param(params, "countryGroupFlag", value=country_group_flag)
        result = await self._request("getVehicleIdsByKTypeNumber", params)
        return self._map_results(result, LinkageTargetDetails)

    # ------------------------------------------------------------------
    # getVehicleIdsByMotor2 (async)
    # ------------------------------------------------------------------

    async def get_vehicle_ids_by_motor(
        self,
        motor_id: int,
        *,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
    ) -> list[LinkageTargetDetails]:
        """Get vehicle IDs that use a specific motor/engine (async).

        Args:
            motor_id: The motor/engine ID.
            favoured_list: Optional favored-list filter.
            country: Optional country override.

        Returns:
            List of :class:`LinkageTargetDetails` models.
        """
        params: dict[str, Any] = {"motorId": motor_id}
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        result = await self._request("getVehicleIdsByMotor2", params)
        return self._map_results(result, LinkageTargetDetails)

    # ------------------------------------------------------------------
    # getVehicleIdsByMark (async)
    # ------------------------------------------------------------------

    async def get_vehicle_ids_by_mark(
        self,
        mark_id: int,
        *,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
    ) -> list[LinkageTargetDetails]:
        """Get vehicle IDs by mark/master data ID (async).

        Args:
            mark_id: The mark/master data ID.
            favoured_list: Optional favored-list filter.
            country: Optional country override.

        Returns:
            List of :class:`LinkageTargetDetails` models.
        """
        params: dict[str, Any] = {"markId": mark_id}
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        result = await self._request("getVehicleIdsByMark", params)
        return self._map_results(result, LinkageTargetDetails)

    # ------------------------------------------------------------------
    # getVehicleIdsByVendorId2 (async)
    # ------------------------------------------------------------------

    async def get_vehicle_ids_by_vendor(
        self,
        vendor_id: int,
        *,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
    ) -> list[LinkageTargetDetails]:
        """Get vehicle IDs by vendor/manufacturer ID (async).

        Args:
            vendor_id: The vendor/manufacturer ID.
            favoured_list: Optional favored-list filter.
            country: Optional country override.

        Returns:
            List of :class:`LinkageTargetDetails` models.
        """
        params: dict[str, Any] = {"vendorId": vendor_id}
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        result = await self._request("getVehicleIdsByVendorId2", params)
        return self._map_results(result, LinkageTargetDetails)

    # ------------------------------------------------------------------
    # getVehicleByIds4 (async)
    # ------------------------------------------------------------------

    async def get_vehicle_by_ids4(
        self,
        car_ids: list[int],
        *,
        linkage_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
        countries_car_selection: str | None = None,
    ) -> list[LinkageTargetDetails]:
        """Get full vehicle details by ``car_id`` list via v4 endpoint (async).

        The ``car_ids`` list is automatically wrapped in
        ``{"array": [...]}`` as required by the API.

        Args:
            car_ids: List of vehicle IDs to fetch details for.
            linkage_target_type: Target type filter (default: PC/LCV).
            favoured_list: Optional favored-list filter.
            country: Optional country override.
            countries_car_selection: Optional countries-car-selection.

        Returns:
            List of :class:`LinkageTargetDetails` models.
        """
        params: dict[str, Any] = {
            "carIds": build_array_param(car_ids),
            "linkageTargetType": linkage_target_type.value,
        }
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        _optional_str_param(
            params,
            "countriesCarSelection",
            countries_car_selection,
        )
        result = await self._request("getVehicleByIds4", params)
        return self._map_results(result, LinkageTargetDetails)

    # ------------------------------------------------------------------
    # getVehiclesByKeyNumberPlates (async)
    # ------------------------------------------------------------------

    async def get_vehicles_by_key_number_plates(
        self,
        key_system_number: int,
        key_system_type: str,
        *,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
        country_group_flag: bool | None = None,
    ) -> list[LinkageTargetDetails]:
        """Get vehicles by key system number and type plates (async).

        Args:
            key_system_number: The key system number.
            key_system_type: The key system type (e.g. ``"K"``).
            favoured_list: Optional favored-list filter.
            country: Optional country override.
            country_group_flag: Optional country-group flag.

        Returns:
            List of :class:`LinkageTargetDetails` models.
        """
        params: dict[str, Any] = {
            "keySystemNumber": key_system_number,
            "keySystemType": key_system_type,
        }
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        _optional_bool_param(params, "countryGroupFlag", value=country_group_flag)
        result = await self._request("getVehiclesByKeyNumberPlates", params)
        return self._map_results(result, LinkageTargetDetails)
