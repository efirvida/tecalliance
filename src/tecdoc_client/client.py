"""Public client facade composing domain services for TecdocToCat Pegasus 3.0 API."""

from __future__ import annotations

from typing import Self

from tecdoc_client.services.article_service import (
    ArticleService,
    AsyncArticleService,
)
from tecdoc_client.services.autocomplete_service import (
    AsyncAutocompleteService,
    AutocompleteService,
)
from tecdoc_client.services.catalog_service import (
    AsyncCatalogService,
    CatalogService,
)
from tecdoc_client.services.reference_service import (
    AsyncReferenceService,
    ReferenceService,
)
from tecdoc_client.services.vehicle_service import (
    AsyncVehicleService,
    VehicleService,
)
from tecdoc_client.services.vin_service import (
    AsyncVinService,
    VinService,
)

_DEFAULT_ENDPOINT = (
    "https://webservice.tecalliance.services/pegasus-3-0/services/"
    "TecdocToCatDLB.jsonEndpoint"
)


class TecdocClient:
    """Synchronous client for the TecdocToCat JSON API.

    Composes domain services for reference data, vehicle search,
    article search, and catalog navigation.
    """

    def __init__(
        self,
        api_key: str,
        endpoint_url: str = _DEFAULT_ENDPOINT,
        provider: int = 10,
        lang: str = "en",
        article_country: str = "DE",
        country: str = "DE",
        timeout: float = 30.0,
    ) -> None:
        self._ref = ReferenceService(
            api_key=api_key,
            endpoint_url=endpoint_url,
            provider=provider,
            lang=lang,
            article_country=article_country,
            country=country,
            timeout=timeout,
        )
        self._vehicle = VehicleService(
            api_key=api_key,
            endpoint_url=endpoint_url,
            provider=provider,
            lang=lang,
            article_country=article_country,
            country=country,
            timeout=timeout,
        )
        self._articles = ArticleService(
            api_key=api_key,
            endpoint_url=endpoint_url,
            provider=provider,
            lang=lang,
            article_country=article_country,
            country=country,
            timeout=timeout,
        )
        self._catalog = CatalogService(
            api_key=api_key,
            endpoint_url=endpoint_url,
            provider=provider,
            lang=lang,
            article_country=article_country,
            country=country,
            timeout=timeout,
        )
        self._vin = VinService(
            api_key=api_key,
            endpoint_url=endpoint_url,
            provider=provider,
            lang=lang,
            article_country=article_country,
            country=country,
            timeout=timeout,
        )
        self._autocomplete = AutocompleteService(
            api_key=api_key,
            endpoint_url=endpoint_url,
            provider=provider,
            lang=lang,
            article_country=article_country,
            country=country,
            timeout=timeout,
        )

    @property
    def reference(self) -> ReferenceService:
        """Access reference data operations (manufacturers, brands, languages, etc.)."""
        return self._ref

    @property
    def vehicles(self) -> VehicleService:
        """Access vehicle search operations (linkage targets, by IDs, by criteria)."""
        return self._vehicle

    @property
    def articles(self) -> ArticleService:
        """Access article search operations."""
        return self._articles

    @property
    def catalog(self) -> CatalogService:
        """Access catalog navigation operations (assembly group tree)."""
        return self._catalog

    @property
    def vin(self) -> VinService:
        """Access VIN-based vehicle lookup operations (decode, OE parts)."""
        return self._vin

    @property
    def autocomplete(self) -> AutocompleteService:
        """Access typeahead autocomplete suggestions."""
        return self._autocomplete

    def close(self) -> None:
        """Close the underlying HTTP clients."""
        self._ref.close()
        self._vehicle.close()
        self._articles.close()
        self._catalog.close()
        self._vin.close()
        self._autocomplete.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()


class AsyncTecdocClient:
    """Asynchronous client for the TecdocToCat JSON API.

    Composes async domain services for reference data, vehicle search,
    article search, and catalog navigation.
    """

    def __init__(
        self,
        api_key: str,
        endpoint_url: str = _DEFAULT_ENDPOINT,
        provider: int = 10,
        lang: str = "en",
        article_country: str = "DE",
        country: str = "DE",
        timeout: float = 30.0,
    ) -> None:
        self._ref = AsyncReferenceService(
            api_key=api_key,
            endpoint_url=endpoint_url,
            provider=provider,
            lang=lang,
            article_country=article_country,
            country=country,
            timeout=timeout,
        )
        self._vehicle = AsyncVehicleService(
            api_key=api_key,
            endpoint_url=endpoint_url,
            provider=provider,
            lang=lang,
            article_country=article_country,
            country=country,
            timeout=timeout,
        )
        self._articles = AsyncArticleService(
            api_key=api_key,
            endpoint_url=endpoint_url,
            provider=provider,
            lang=lang,
            article_country=article_country,
            country=country,
            timeout=timeout,
        )
        self._catalog = AsyncCatalogService(
            api_key=api_key,
            endpoint_url=endpoint_url,
            provider=provider,
            lang=lang,
            article_country=article_country,
            country=country,
            timeout=timeout,
        )
        self._vin = AsyncVinService(
            api_key=api_key,
            endpoint_url=endpoint_url,
            provider=provider,
            lang=lang,
            article_country=article_country,
            country=country,
            timeout=timeout,
        )
        self._autocomplete = AsyncAutocompleteService(
            api_key=api_key,
            endpoint_url=endpoint_url,
            provider=provider,
            lang=lang,
            article_country=article_country,
            country=country,
            timeout=timeout,
        )

    @property
    def reference(self) -> AsyncReferenceService:
        """Access reference data operations (manufacturers, brands, languages, etc.)."""
        return self._ref

    @property
    def vehicles(self) -> AsyncVehicleService:
        """Access vehicle search operations (linkage targets, by IDs, by criteria)."""
        return self._vehicle

    @property
    def articles(self) -> AsyncArticleService:
        """Access article search operations."""
        return self._articles

    @property
    def catalog(self) -> AsyncCatalogService:
        """Access catalog navigation operations (assembly group tree)."""
        return self._catalog

    @property
    def vin(self) -> AsyncVinService:
        """Access VIN-based vehicle lookup operations (decode, OE parts)."""
        return self._vin

    @property
    def autocomplete(self) -> AsyncAutocompleteService:
        """Access typeahead autocomplete suggestions."""
        return self._autocomplete

    async def aclose(self) -> None:
        """Close the underlying async HTTP clients."""
        await self._ref.aclose()
        await self._vehicle.aclose()
        await self._articles.aclose()
        await self._catalog.aclose()
        await self._vin.aclose()
        await self._autocomplete.aclose()

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(self, *args: object) -> None:
        await self.aclose()
