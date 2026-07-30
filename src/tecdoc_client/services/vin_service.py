"""VIN-based vehicle lookup — decode VIN to vehicle data and OE parts."""

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from tecdoc_client.enums import FavoredList
from tecdoc_client.models.vehicle import VinDetails, VinPart
from tecdoc_client.services.base import AsyncBaseService, BaseService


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


class VinService(BaseService):
    """Synchronous service for TecdocToCat VIN-based vehicle lookups."""

    # ------------------------------------------------------------------
    # getVehicleDataByVINExt
    # ------------------------------------------------------------------

    def get_vehicle_data_by_vin(
        self,
        vin: str,
        *,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
        country_group_flag: bool | None = None,
    ) -> VinDetails:
        """Decode vehicle data from a VIN.

        Args:
            vin: The vehicle identification number (17 chars, uppercase).
            favoured_list: Optional favored-list filter.
            country: Optional country override.
            country_group_flag: Optional country-group flag.

        Returns:
            :class:`VinDetails` with decoded vehicle data.
            Returns an empty ``VinDetails`` (all fields ``None``) when
            the VIN is not recognized by the API.
        """
        params: dict[str, Any] = {"vin": vin}
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        _optional_bool_param(params, "countryGroupFlag", value=country_group_flag)
        raw_items, _ = self._request_raw("getVehicleDataByVINExt", params)
        parsed: list[VinDetails] = self._map_results(raw_items, VinDetails)
        return (
            parsed[0]
            if parsed
            else VinDetails(
                carId=None,
                manuId=None,
                manuName=None,
                modelId=None,
                modelName=None,
                typeNumber=None,
                yearOfConstruction=None,
                motorType=None,
                fuelTypeName=None,
                powerHp=None,
                powerKw=None,
                cylinderCapacity=None,
                vin=None,
            )
        )

    # ------------------------------------------------------------------
    # getPartsByVINExt
    # ------------------------------------------------------------------

    def get_parts_by_vin(
        self,
        vin: str,
        *,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
        country_group_flag: bool | None = None,
    ) -> list[VinPart]:
        """Get OE parts linked to a decoded VIN.

        Args:
            vin: The vehicle identification number (17 chars, uppercase).
            favoured_list: Optional favored-list filter.
            country: Optional country override.
            country_group_flag: Optional country-group flag.

        Returns:
            List of :class:`VinPart` models, one per OE part reference.
            Returns an empty list when no parts are found.
        """
        params: dict[str, Any] = {"vin": vin}
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        _optional_bool_param(params, "countryGroupFlag", value=country_group_flag)
        result = self._request("getPartsByVINExt", params)
        return self._map_results(result, VinPart)


class AsyncVinService(AsyncBaseService):
    """Asynchronous service for TecdocToCat VIN-based vehicle lookups."""

    # ------------------------------------------------------------------
    # getVehicleDataByVINExt
    # ------------------------------------------------------------------

    async def get_vehicle_data_by_vin(
        self,
        vin: str,
        *,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
        country_group_flag: bool | None = None,
    ) -> VinDetails:
        """Decode vehicle data from a VIN (async).

        Args:
            vin: The vehicle identification number (17 chars, uppercase).
            favoured_list: Optional favored-list filter.
            country: Optional country override.
            country_group_flag: Optional country-group flag.

        Returns:
            :class:`VinDetails` with decoded vehicle data.
            Returns an empty ``VinDetails`` (all fields ``None``) when
            the VIN is not recognized by the API.
        """
        params: dict[str, Any] = {"vin": vin}
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        _optional_bool_param(params, "countryGroupFlag", value=country_group_flag)
        raw_items, _ = await self._request_raw("getVehicleDataByVINExt", params)
        parsed: list[VinDetails] = self._map_results(raw_items, VinDetails)
        return (
            parsed[0]
            if parsed
            else VinDetails(
                carId=None,
                manuId=None,
                manuName=None,
                modelId=None,
                modelName=None,
                typeNumber=None,
                yearOfConstruction=None,
                motorType=None,
                fuelTypeName=None,
                powerHp=None,
                powerKw=None,
                cylinderCapacity=None,
                vin=None,
            )
        )

    # ------------------------------------------------------------------
    # getPartsByVINExt
    # ------------------------------------------------------------------

    async def get_parts_by_vin(
        self,
        vin: str,
        *,
        favoured_list: FavoredList | None = None,
        country: str | None = None,
        country_group_flag: bool | None = None,
    ) -> list[VinPart]:
        """Get OE parts linked to a decoded VIN (async).

        Args:
            vin: The vehicle identification number (17 chars, uppercase).
            favoured_list: Optional favored-list filter.
            country: Optional country override.
            country_group_flag: Optional country-group flag.

        Returns:
            List of :class:`VinPart` models, one per OE part reference.
            Returns an empty list when no parts are found.
        """
        params: dict[str, Any] = {"vin": vin}
        _set_favoured_list(params, favoured_list)
        _optional_str_param(params, "country", country)
        _optional_bool_param(params, "countryGroupFlag", value=country_group_flag)
        result = await self._request("getPartsByVINExt", params)
        return self._map_results(result, VinPart)
