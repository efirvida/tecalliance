"""Dynamic data management — addDynamicAddress, addDynamicAPIKey."""

from __future__ import annotations

from typing import Any

from tecdoc_client.services.base import AsyncBaseService, BaseService


def _optional_str_param(params: dict[str, Any], key: str, value: str | None) -> None:
    if value is not None:
        params[key] = value


def _optional_int_param(params: dict[str, Any], key: str, value: int | None) -> None:
    if value is not None:
        params[key] = value


def _optional_bool_param(params: dict[str, Any], key: str, *, value: bool | None) -> None:
    if value is not None:
        params[key] = value


class DynamicService(BaseService):
    """Synchronous service for TecdocToCat dynamic data management."""

    # ------------------------------------------------------------------
    # addDynamicAddress
    # ------------------------------------------------------------------

    def add_dynamic_address(
        self,
        address: str,
        *,
        provider: int | None = None,
        country: str | None = None,
        zip_code: str | None = None,
        city: str | None = None,
        name: str | None = None,
        phone: str | None = None,
        fax: str | None = None,
        email: str | None = None,
        url: str | None = None,
        contact_person: str | None = None,
        is_active: bool | None = None,
    ) -> list[dict[str, Any]]:
        """Add a dynamic address.

        Args:
            address: The address text/line.
            provider: Optional provider ID.
            country: Optional country.
            zip_code: Optional zip/postal code.
            city: Optional city.
            name: Optional name.
            phone: Optional phone number.
            fax: Optional fax number.
            email: Optional email address.
            url: Optional URL.
            contact_person: Optional contact person.
            is_active: Optional active flag.

        Returns:
            List of response dicts from the API.
        """
        params: dict[str, Any] = {"address": address}
        _optional_int_param(params, "provider", provider)
        _optional_str_param(params, "country", country)
        _optional_str_param(params, "zipCode", zip_code)
        _optional_str_param(params, "city", city)
        _optional_str_param(params, "name", name)
        _optional_str_param(params, "phone", phone)
        _optional_str_param(params, "fax", fax)
        _optional_str_param(params, "email", email)
        _optional_str_param(params, "url", url)
        _optional_str_param(params, "contactPerson", contact_person)
        _optional_bool_param(params, "isActive", value=is_active)
        return self._request("addDynamicAddress", params)

    # ------------------------------------------------------------------
    # addDynamicAPIKey
    # ------------------------------------------------------------------

    def add_dynamic_api_key(
        self,
        api_key: str,
        *,
        description: str | None = None,
        is_active: bool | None = None,
    ) -> list[dict[str, Any]]:
        """Add a dynamic API key.

        Args:
            api_key: The API key value.
            description: Optional description for the key.
            is_active: Optional active flag.

        Returns:
            List of response dicts from the API.
        """
        params: dict[str, Any] = {"apiKey": api_key}
        _optional_str_param(params, "description", description)
        _optional_bool_param(params, "isActive", value=is_active)
        return self._request("addDynamicAPIKey", params)


class AsyncDynamicService(AsyncBaseService):
    """Asynchronous service for TecdocToCat dynamic data management."""

    # ------------------------------------------------------------------
    # addDynamicAddress
    # ------------------------------------------------------------------

    async def add_dynamic_address(
        self,
        address: str,
        *,
        provider: int | None = None,
        country: str | None = None,
        zip_code: str | None = None,
        city: str | None = None,
        name: str | None = None,
        phone: str | None = None,
        fax: str | None = None,
        email: str | None = None,
        url: str | None = None,
        contact_person: str | None = None,
        is_active: bool | None = None,
    ) -> list[dict[str, Any]]:
        """Add a dynamic address (async).

        Args:
            address: The address text/line.
            provider: Optional provider ID.
            country: Optional country.
            zip_code: Optional zip/postal code.
            city: Optional city.
            name: Optional name.
            phone: Optional phone number.
            fax: Optional fax number.
            email: Optional email address.
            url: Optional URL.
            contact_person: Optional contact person.
            is_active: Optional active flag.

        Returns:
            List of response dicts from the API.
        """
        params: dict[str, Any] = {"address": address}
        _optional_int_param(params, "provider", provider)
        _optional_str_param(params, "country", country)
        _optional_str_param(params, "zipCode", zip_code)
        _optional_str_param(params, "city", city)
        _optional_str_param(params, "name", name)
        _optional_str_param(params, "phone", phone)
        _optional_str_param(params, "fax", fax)
        _optional_str_param(params, "email", email)
        _optional_str_param(params, "url", url)
        _optional_str_param(params, "contactPerson", contact_person)
        _optional_bool_param(params, "isActive", value=is_active)
        return await self._request("addDynamicAddress", params)

    # ------------------------------------------------------------------
    # addDynamicAPIKey
    # ------------------------------------------------------------------

    async def add_dynamic_api_key(
        self,
        api_key: str,
        *,
        description: str | None = None,
        is_active: bool | None = None,
    ) -> list[dict[str, Any]]:
        """Add a dynamic API key (async).

        Args:
            api_key: The API key value.
            description: Optional description for the key.
            is_active: Optional active flag.

        Returns:
            List of response dicts from the API.
        """
        params: dict[str, Any] = {"apiKey": api_key}
        _optional_str_param(params, "description", description)
        _optional_bool_param(params, "isActive", value=is_active)
        return await self._request("addDynamicAPIKey", params)
