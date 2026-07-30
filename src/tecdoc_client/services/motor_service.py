"""Motor/engine service — motor by IDs, criteria search, car-type term search."""

from __future__ import annotations

from typing import Any

from tecdoc_client.enums import FavoredList, LinkageTargetType
from tecdoc_client.models.vehicle import MotorCriteria, MotorDetails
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


class MotorService(BaseService):
    """Synchronous service for TecdocToCat motor/engine operations."""

    # ------------------------------------------------------------------
    # getMotorByIds2
    # ------------------------------------------------------------------

    def get_motor_by_ids(
        self,
        motor_ids: list[int],
        *,
        linkage_target_type: LinkageTargetType = LinkageTargetType.MOTOR,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
    ) -> list[MotorDetails]:
        """Get full motor/engine details by ``motor_id`` list.

        The ``motor_ids`` list is automatically wrapped in
        ``{"array": [...]}`` as required by the API.

        Args:
            motor_ids: List of motor IDs to fetch details for.
            linkage_target_type: Target type filter (default: Motor).
            favoured_list: Optional favored-list filter.
            country: Optional country override.

        Returns:
            List of :class:`MotorDetails` models.
        """
        params: dict[str, Any] = {
            "motorIds": build_array_param(motor_ids),
            "linkageTargetType": linkage_target_type.value,
        }
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        result = self._request("getMotorByIds2", params)
        return self._map_results(result, MotorDetails)

    # ------------------------------------------------------------------
    # getMotorIdsByManuIdCriteria2
    # ------------------------------------------------------------------

    def get_motor_ids_by_manu_criteria(
        self,
        manu_id: int,
        *,
        model_id: int | None = None,
        car_type: LinkageTargetType | None = None,
        year_of_construction: int | None = None,
        fuel_type_id: int | None = None,
        cylinder_capacity_from: int | None = None,
        cylinder_capacity_to: int | None = None,
        power_hp_from: int | None = None,
        power_hp_to: int | None = None,
        power_hp_type: bool | None = None,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
        country_group_flag: bool | None = None,
    ) -> list[MotorCriteria]:
        """Search motor/engine IDs by manufacturer and technical criteria.

        Returns summary data per matching motor.  For full details, pass
        the resulting ``motor_id`` values to :meth:`get_motor_by_ids`.

        Args:
            manu_id: Manufacturer ID filter.
            model_id: Optional model ID filter.
            car_type: Optional vehicle type filter.
            year_of_construction: Optional year filter.
            fuel_type_id: Optional fuel type ID filter.
            cylinder_capacity_from: Optional min cylinder capacity (cc).
            cylinder_capacity_to: Optional max cylinder capacity (cc).
            power_hp_from: Optional min power (HP).
            power_hp_to: Optional max power (HP).
            power_hp_type: Optional power type flag.
            favoured_list: Optional favored-list filter.
            country: Optional country override.
            country_group_flag: Optional country-group flag.

        Returns:
            List of :class:`MotorCriteria` models.
        """
        params: dict[str, Any] = {"manuId": manu_id}
        _optional_int_param(params, "modelId", model_id)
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
        _optional_str_param(params, "country", country)
        _optional_bool_param(params, "countryGroupFlag", value=country_group_flag)
        result = self._request("getMotorIdsByManuIdCriteria2", params)
        return self._map_results(result, MotorCriteria)

    # ------------------------------------------------------------------
    # getMotorsByCarTypeManuIdTerm2
    # ------------------------------------------------------------------

    def get_motors_by_car_type_manu_term(
        self,
        manu_id: int,
        *,
        car_type: LinkageTargetType | None = None,
        search_term: str | None = None,
        model_id: int | None = None,
        year_of_construction: int | None = None,
        fuel_type_id: int | None = None,
        cylinder_capacity_from: int | None = None,
        cylinder_capacity_to: int | None = None,
        power_hp_from: int | None = None,
        power_hp_to: int | None = None,
        power_hp_type: bool | None = None,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
        country_group_flag: bool | None = None,
    ) -> list[MotorDetails]:
        """Search motors by car type, manufacturer, and term.

        Args:
            manu_id: Manufacturer ID.
            car_type: Optional vehicle type filter.
            search_term: Optional text-based search term.
            model_id: Optional model ID filter.
            year_of_construction: Optional year filter.
            fuel_type_id: Optional fuel type ID filter.
            cylinder_capacity_from: Optional min cylinder capacity (cc).
            cylinder_capacity_to: Optional max cylinder capacity (cc).
            power_hp_from: Optional min power (HP).
            power_hp_to: Optional max power (HP).
            power_hp_type: Optional power type flag.
            favoured_list: Optional favored-list filter.
            country: Optional country override.
            country_group_flag: Optional country-group flag.

        Returns:
            List of :class:`MotorDetails` models.
        """
        params: dict[str, Any] = {"manuId": manu_id}
        if car_type is not None:
            params["carType"] = car_type.value
        _optional_str_param(params, "searchTerm", search_term)
        _optional_int_param(params, "modelId", model_id)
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
        _optional_str_param(params, "country", country)
        _optional_bool_param(params, "countryGroupFlag", value=country_group_flag)
        result = self._request("getMotorsByCarTypeManuIdTerm2", params)
        return self._map_results(result, MotorDetails)


class AsyncMotorService(AsyncBaseService):
    """Asynchronous service for TecdocToCat motor/engine operations."""

    # ------------------------------------------------------------------
    # getMotorByIds2
    # ------------------------------------------------------------------

    async def get_motor_by_ids(
        self,
        motor_ids: list[int],
        *,
        linkage_target_type: LinkageTargetType = LinkageTargetType.MOTOR,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
    ) -> list[MotorDetails]:
        """Get full motor/engine details by ``motor_id`` list (async).

        The ``motor_ids`` list is automatically wrapped in
        ``{"array": [...]}`` as required by the API.

        Args:
            motor_ids: List of motor IDs to fetch details for.
            linkage_target_type: Target type filter (default: Motor).
            favoured_list: Optional favored-list filter.
            country: Optional country override.

        Returns:
            List of :class:`MotorDetails` models.
        """
        params: dict[str, Any] = {
            "motorIds": build_array_param(motor_ids),
            "linkageTargetType": linkage_target_type.value,
        }
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        result = await self._request("getMotorByIds2", params)
        return self._map_results(result, MotorDetails)

    # ------------------------------------------------------------------
    # getMotorIdsByManuIdCriteria2
    # ------------------------------------------------------------------

    async def get_motor_ids_by_manu_criteria(
        self,
        manu_id: int,
        *,
        model_id: int | None = None,
        car_type: LinkageTargetType | None = None,
        year_of_construction: int | None = None,
        fuel_type_id: int | None = None,
        cylinder_capacity_from: int | None = None,
        cylinder_capacity_to: int | None = None,
        power_hp_from: int | None = None,
        power_hp_to: int | None = None,
        power_hp_type: bool | None = None,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
        country_group_flag: bool | None = None,
    ) -> list[MotorCriteria]:
        """Search motor/engine IDs by manufacturer and technical criteria (async).

        Args:
            manu_id: Manufacturer ID filter.
            model_id: Optional model ID filter.
            car_type: Optional vehicle type filter.
            year_of_construction: Optional year filter.
            fuel_type_id: Optional fuel type ID filter.
            cylinder_capacity_from: Optional min cylinder capacity (cc).
            cylinder_capacity_to: Optional max cylinder capacity (cc).
            power_hp_from: Optional min power (HP).
            power_hp_to: Optional max power (HP).
            power_hp_type: Optional power type flag.
            favoured_list: Optional favored-list filter.
            country: Optional country override.
            country_group_flag: Optional country-group flag.

        Returns:
            List of :class:`MotorCriteria` models.
        """
        params: dict[str, Any] = {"manuId": manu_id}
        _optional_int_param(params, "modelId", model_id)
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
        _optional_str_param(params, "country", country)
        _optional_bool_param(params, "countryGroupFlag", value=country_group_flag)
        result = await self._request("getMotorIdsByManuIdCriteria2", params)
        return self._map_results(result, MotorCriteria)

    # ------------------------------------------------------------------
    # getMotorsByCarTypeManuIdTerm2
    # ------------------------------------------------------------------

    async def get_motors_by_car_type_manu_term(
        self,
        manu_id: int,
        *,
        car_type: LinkageTargetType | None = None,
        search_term: str | None = None,
        model_id: int | None = None,
        year_of_construction: int | None = None,
        fuel_type_id: int | None = None,
        cylinder_capacity_from: int | None = None,
        cylinder_capacity_to: int | None = None,
        power_hp_from: int | None = None,
        power_hp_to: int | None = None,
        power_hp_type: bool | None = None,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
        country_group_flag: bool | None = None,
    ) -> list[MotorDetails]:
        """Search motors by car type, manufacturer, and term (async).

        Args:
            manu_id: Manufacturer ID.
            car_type: Optional vehicle type filter.
            search_term: Optional text-based search term.
            model_id: Optional model ID filter.
            year_of_construction: Optional year filter.
            fuel_type_id: Optional fuel type ID filter.
            cylinder_capacity_from: Optional min cylinder capacity (cc).
            cylinder_capacity_to: Optional max cylinder capacity (cc).
            power_hp_from: Optional min power (HP).
            power_hp_to: Optional max power (HP).
            power_hp_type: Optional power type flag.
            favoured_list: Optional favored-list filter.
            country: Optional country override.
            country_group_flag: Optional country-group flag.

        Returns:
            List of :class:`MotorDetails` models.
        """
        params: dict[str, Any] = {"manuId": manu_id}
        if car_type is not None:
            params["carType"] = car_type.value
        _optional_str_param(params, "searchTerm", search_term)
        _optional_int_param(params, "modelId", model_id)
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
        _optional_str_param(params, "country", country)
        _optional_bool_param(params, "countryGroupFlag", value=country_group_flag)
        result = await self._request("getMotorsByCarTypeManuIdTerm2", params)
        return self._map_results(result, MotorDetails)
