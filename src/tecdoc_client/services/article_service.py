"""Article search service — full Phase 2 coverage (6 operations)."""

from __future__ import annotations

from typing import Any

from tecdoc_client.enums import ArticleDetailMode, ArticleIncludeFlag, LinkageTargetType
from tecdoc_client.models.article import (
    AccessoryListRecord,
    ArticleManufacturerLink,
    ArticleRecord,
    ArticleSearchResult,
    ArticleSummary,
    PartsListRecord,
)
from tecdoc_client.models.catalog import GenericArticle
from tecdoc_client.services.base import AsyncBaseService, BaseService
from tecdoc_client.utils import build_array_param, split_batch

# ---------------------------------------------------------------------------
# Helpers — match vehicle_service.py patterns
# ---------------------------------------------------------------------------


def _optional_int_param(params: dict[str, Any], key: str, value: int | None) -> None:
    """Set a camelCase key in *params* when *value* is not ``None``."""
    if value is not None:
        params[key] = value


def _optional_str_param(params: dict[str, Any], key: str, value: str | None) -> None:
    """Set a camelCase key in *params* when *value* is not ``None``."""
    if value is not None:
        params[key] = value


def _optional_bool_param(params: dict[str, Any], key: str, *, value: bool | None) -> None:
    """Set a camelCase key in *params* when *value* is not ``None``."""
    if value is not None:
        params[key] = value


def _serialize_flags(flags: list[ArticleIncludeFlag] | None) -> dict[str, bool]:
    """Convert a list of ArticleIncludeFlag values into a ``{camelCase: True}`` dict.

    Returns an empty dict when *flags* is ``None`` or empty.
    """
    if not flags:
        return {}
    return {flag.value: True for flag in flags}


# ---------------------------------------------------------------------------
# Sync service
# ---------------------------------------------------------------------------


class ArticleService(BaseService):
    """Synchronous service for TecdocToCat article search operations."""

    # ------------------------------------------------------------------
    # search_articles (Phase 1 — unchanged)
    # ------------------------------------------------------------------

    def search_articles(
        self,
        article_number: str,
        *,
        number_type: str | None = None,
        search_exact: bool = False,
        brand_id: int | None = None,
        generic_article_id: int | None = None,
    ) -> list[ArticleSummary]:
        """Search articles by number. Returns matching article summaries.

        Args:
            article_number: Article number to search for (e.g. OEM or supplier number).
            number_type: Type of article number (0-12). Corresponds to the API ``numberType``.
            search_exact: If ``True``, perform an exact match instead of prefix-like.
            brand_id: Optional brand ID filter (maps to ``brandNo``).
            generic_article_id: Optional generic article ID filter.

        Returns:
            List of :class:`ArticleSummary` models.
        """
        params: dict[str, Any] = {"articleNumber": article_number}
        if number_type is not None:
            params["numberType"] = number_type
        if search_exact:
            params["searchExact"] = search_exact
        if brand_id is not None:
            params["brandId"] = brand_id
        if generic_article_id is not None:
            params["genericArticleId"] = generic_article_id
        result = self._request(
            "getArticleDirectSearchAllNumbersWithState",
            params,
        )
        return self._map_results(result, ArticleSummary)

    # ------------------------------------------------------------------
    # get_articles — flagship search (Pattern B via _request_raw)
    # ------------------------------------------------------------------

    def get_articles(
        self,
        *,
        article_number: str | None = None,
        mfr_id: int | None = None,
        generic_article_id: int | None = None,
        number_type: str | None = None,
        search_exact: bool | None = None,
        brand_id: int | None = None,
        lang: str | None = None,
        page: int | None = None,
        per_page: int | None = None,
        include_flags: list[ArticleIncludeFlag] | None = None,
    ) -> ArticleSearchResult:
        """Search articles with full detail flags and pagination.

        This is the flagship article search supporting 40+ include flags,
        multiple search criteria, and pagination metadata.

        Args:
            article_number: Optional article number search.
            mfr_id: Optional manufacturer ID filter.
            generic_article_id: Optional generic article type filter.
            number_type: Type of article number (0-12).
            search_exact: Exact match flag.
            brand_id: Optional brand ID filter.
            lang: Optional language override.
            page: Page number (1-indexed).
            per_page: Results per page.
            include_flags: List of :class:`ArticleIncludeFlag` values
                requesting nested detail data.

        Returns:
            :class:`ArticleSearchResult` with parsed articles and pagination metadata.
        """
        params: dict[str, Any] = {**_serialize_flags(include_flags)}
        _optional_str_param(params, "articleNumber", article_number)
        _optional_int_param(params, "mfrId", mfr_id)
        _optional_int_param(params, "genericArticleId", generic_article_id)
        _optional_str_param(params, "numberType", number_type)
        _optional_bool_param(params, "searchExact", value=search_exact)
        _optional_int_param(params, "brandId", brand_id)
        _optional_str_param(params, "lang", lang)
        _optional_int_param(params, "page", page)
        _optional_int_param(params, "perPage", per_page)
        raw_items, raw_response = self._request_raw("getArticles", params)
        return ArticleSearchResult(
            articles=[ArticleRecord(**item) for item in raw_items],
            totalMatchingArticles=raw_response.get("totalMatchingArticles"),
            maxAllowedPage=raw_response.get("maxAllowedPage"),
        )

    # ------------------------------------------------------------------
    # get_assigned_articles — overview / detail
    # ------------------------------------------------------------------

    def get_assigned_articles(
        self,
        article_id_pairs: list[tuple[int, int]],
        *,
        linking_target_id: int | None = None,
        linking_target_type: str | None = None,
        mode: ArticleDetailMode = ArticleDetailMode.OVERVIEW,
        include_flags: list[ArticleIncludeFlag] | None = None,
    ) -> list[ArticleRecord]:
        """Get articles assigned to vehicles via ``getAssignedArticlesByIds6``.

        Args:
            article_id_pairs: List of ``(car_id, article_id)`` pairs.
            linking_target_id: Optional linking target ID filter.
            linking_target_type: Optional linking target type (e.g. ``"P"``).
            mode: ``overview`` returns basic fields only,
                ``detail`` includes the nested data specified by *include_flags*.
            include_flags: List of :class:`ArticleIncludeFlag` values.
                Only applied in ``detail`` mode.

        Returns:
            List of :class:`ArticleRecord` models.
        """
        params: dict[str, Any] = {
            "articleIdPairs": build_array_param(
                [{"carId": cid, "articleId": aid} for cid, aid in article_id_pairs],
            ),
        }
        _optional_int_param(params, "linkingTargetId", linking_target_id)
        _optional_str_param(params, "linkingTargetType", linking_target_type)
        if mode == ArticleDetailMode.DETAIL and include_flags:
            params.update(_serialize_flags(include_flags))
        result = self._request("getAssignedArticlesByIds6", params)
        return self._map_results(result, ArticleRecord)

    # ------------------------------------------------------------------
    # get_direct_articles — auto batch split (>25 IDs)
    # ------------------------------------------------------------------

    def get_direct_articles(
        self,
        article_ids: list[int],
        *,
        include_flags: list[ArticleIncludeFlag] | None = None,
    ) -> list[ArticleRecord]:
        """Get articles by their direct IDs via ``getDirectArticlesByIds6``.

        Input lists exceeding 25 IDs are automatically split into
        multiple sequential API calls and results are concatenated.

        Args:
            article_ids: List of article IDs (any length).
            include_flags: List of :class:`ArticleIncludeFlag` values.

        Returns:
            List of :class:`ArticleRecord` models in the same order
            as the input IDs (best-effort; the API may reorder or omit).
        """
        all_results: list[ArticleRecord] = []
        for batch in split_batch(article_ids, chunk_size=25):
            params: dict[str, Any] = {
                "articleIds": build_array_param(batch),
                **_serialize_flags(include_flags),
            }
            result = self._request("getDirectArticlesByIds6", params)
            all_results.extend(self._map_results(result, ArticleRecord))
        return all_results

    # ------------------------------------------------------------------
    # get_article_part_list
    # ------------------------------------------------------------------

    def get_article_part_list(
        self,
        article_id: int,
        *,
        article_link_id: int | None = None,
    ) -> list[PartsListRecord]:
        """Get the assembly part list for an article.

        Args:
            article_id: The article ID.
            article_link_id: Optional article link ID filter.

        Returns:
            List of :class:`PartsListRecord` models.
        """
        params: dict[str, Any] = {"articleId": article_id}
        _optional_int_param(params, "articleLinkId", article_link_id)
        result = self._request("getArticlePartList", params)
        return self._map_results(result, PartsListRecord)

    # ------------------------------------------------------------------
    # get_article_accessory_list4
    # ------------------------------------------------------------------

    def get_article_accessory_list(
        self,
        article_id: int,
        *,
        article_link_id: int | None = None,
    ) -> list[AccessoryListRecord]:
        """Get the accessory list for an article.

        Args:
            article_id: The article ID.
            article_link_id: Optional article link ID filter.

        Returns:
            List of :class:`AccessoryListRecord` models.
        """
        params: dict[str, Any] = {"articleId": article_id}
        _optional_int_param(params, "articleLinkId", article_link_id)
        result = self._request("getArticleAccessoryList4", params)
        return self._map_results(result, AccessoryListRecord)

    # ------------------------------------------------------------------
    # get_article_linkages — v3 + v4 via _request_raw
    # ------------------------------------------------------------------

    def get_article_linkages(
        self,
        article_id: int,
        linking_target_type: str,
        *,
        article_link_id: int | None = None,
        page: int | None = None,
        per_page: int | None = None,
        variant: int = 3,
    ) -> ArticleSearchResult:
        """Get article-to-linkage-target linkages (v3 or v4).

        Args:
            article_id: The article ID.
            linking_target_type: The linkage target type (e.g. ``"P"``, ``"M"``).
            article_link_id: Optional article link ID filter.
            page: Optional page number for paginated results.
            per_page: Optional results per page.
            variant: API variant — ``3`` calls ``getArticleLinkedAllLinkingTarget3``,
                ``4`` calls ``getArticleLinkedAllLinkingTarget4``.

        Returns:
            :class:`ArticleSearchResult` with linkage records and pagination metadata.
        """
        method_name = f"getArticleLinkedAllLinkingTarget{variant}"
        params: dict[str, Any] = {
            "articleId": article_id,
            "linkingTargetType": linking_target_type,
        }
        _optional_int_param(params, "articleLinkId", article_link_id)
        _optional_int_param(params, "page", page)
        _optional_int_param(params, "perPage", per_page)
        raw_items, raw_response = self._request_raw(method_name, params)
        return ArticleSearchResult(
            articles=[ArticleRecord(**{**item, "linkages": [item]}) for item in raw_items],
            totalMatchingArticles=raw_response.get("totalMatchingArticles"),
            maxAllowedPage=raw_response.get("maxAllowedPage"),
        )

    # ------------------------------------------------------------------
    # getLinkedArticles
    # ------------------------------------------------------------------

    def get_linked_articles(
        self,
        article_id: int,
        *,
        linking_target_id: int | None = None,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        article_link_id: int | None = None,
        page: int | None = None,
        per_page: int | None = None,
    ) -> ArticleSearchResult:
        """Get articles linked to the given article.

        Args:
            article_id: The source article ID.
            linking_target_id: Optional linking target ID filter.
            linking_target_type: Linkage target type filter.
            article_link_id: Optional article link ID filter.
            page: Optional page number.
            per_page: Optional results per page.

        Returns:
            :class:`ArticleSearchResult` with linked article records.
        """
        params: dict[str, Any] = {
            "articleId": article_id,
            "linkingTargetType": linking_target_type.value,
        }
        _optional_int_param(params, "articleLinkId", article_link_id)
        _optional_int_param(params, "linkingTargetId", linking_target_id)
        _optional_int_param(params, "page", page)
        _optional_int_param(params, "perPage", per_page)
        raw_items, raw_response = self._request_raw("getLinkedArticles", params)
        return ArticleSearchResult(
            articles=[ArticleRecord(**item) for item in raw_items],
            totalMatchingArticles=raw_response.get("totalMatchingArticles"),
            maxAllowedPage=raw_response.get("maxAllowedPage"),
        )

    # ------------------------------------------------------------------
    # getLinkedBrands
    # ------------------------------------------------------------------

    def get_linked_brands(
        self,
        article_id: int,
        *,
        linking_target_id: int | None = None,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
    ) -> list[dict[str, Any]]:
        """Get brands linked to an article.

        Args:
            article_id: The source article ID.
            linking_target_id: Optional linking target ID filter.
            linking_target_type: Linkage target type filter.

        Returns:
            List of raw dicts with linked brand information.
        """
        params: dict[str, Any] = {
            "articleId": article_id,
            "linkingTargetType": linking_target_type.value,
        }
        _optional_int_param(params, "linkingTargetId", linking_target_id)
        return self._request("getLinkedBrands", params)

    # ------------------------------------------------------------------
    # getGenericArticles
    # ------------------------------------------------------------------

    def get_generic_articles(
        self,
        *,
        assembly_group_node_id: int,
        linking_target_id: int,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        country: str | None = None,
    ) -> list[GenericArticle]:
        """Get generic articles for an assembly group node.

        Args:
            assembly_group_node_id: The assembly group node ID.
            linking_target_id: The linkage target ID.
            linking_target_type: Linkage target type filter.
            country: Optional country override.

        Returns:
            List of :class:`GenericArticle` models.
        """
        params: dict[str, Any] = {
            "assemblyGroupNodeId": assembly_group_node_id,
            "linkingTargetId": linking_target_id,
            "linkingTargetType": linking_target_type.value,
        }
        _optional_str_param(params, "country", country)
        result = self._request("getGenericArticles", params)
        return self._map_results(result, GenericArticle)

    # ------------------------------------------------------------------
    # getGenericArticlesByManufacturer6
    # ------------------------------------------------------------------

    def get_generic_articles_by_manufacturer(
        self,
        *,
        assembly_group_node_id: int,
        manu_id: int,
        linking_target_id: int,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        country: str | None = None,
    ) -> list[GenericArticle]:
        """Get generic articles filtered by manufacturer.

        Args:
            assembly_group_node_id: The assembly group node ID.
            manu_id: The manufacturer ID filter.
            linking_target_id: The linkage target ID.
            linking_target_type: Linkage target type filter.
            country: Optional country override.

        Returns:
            List of :class:`GenericArticle` models.
        """
        params: dict[str, Any] = {
            "assemblyGroupNodeId": assembly_group_node_id,
            "manuId": manu_id,
            "linkingTargetId": linking_target_id,
            "linkingTargetType": linking_target_type.value,
        }
        _optional_str_param(params, "country", country)
        result = self._request("getGenericArticlesByManufacturer6", params)
        return self._map_results(result, GenericArticle)

    # ------------------------------------------------------------------
    # getArticleLinkedAllLinkingTargetsByIds3
    # ------------------------------------------------------------------

    def get_article_linked_targets_by_ids(
        self,
        article_ids: list[int],
        *,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        page: int | None = None,
        per_page: int | None = None,
    ) -> ArticleSearchResult:
        """Get linkage targets for multiple articles by IDs.

        Args:
            article_ids: List of article IDs.
            linking_target_type: Linkage target type filter.
            page: Optional page number.
            per_page: Optional results per page.

        Returns:
            :class:`ArticleSearchResult` with linkage records.
        """
        params: dict[str, Any] = {
            "articleIds": build_array_param(article_ids),
            "linkingTargetType": linking_target_type.value,
        }
        _optional_int_param(params, "page", page)
        _optional_int_param(params, "perPage", per_page)
        raw_items, raw_response = self._request_raw(
            "getArticleLinkedAllLinkingTargetsByIds3",
            params,
        )
        return ArticleSearchResult(
            articles=[ArticleRecord(**{**item, "linkages": [item]}) for item in raw_items],
            totalMatchingArticles=raw_response.get("totalMatchingArticles"),
            maxAllowedPage=raw_response.get("maxAllowedPage"),
        )

    # ------------------------------------------------------------------
    # getArticleLinkedAllLinkingTargetManufacturer
    # ------------------------------------------------------------------

    def get_article_linked_manufacturers(
        self,
        *,
        article_id: int,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        article_link_id: int | None = None,
        country: str | None = None,
    ) -> list[ArticleManufacturerLink]:
        """Get linked manufacturers for an article.

        Args:
            article_id: The article ID.
            linking_target_type: Linkage target type filter.
            article_link_id: Optional article link ID filter.
            country: Optional country override.

        Returns:
            List of :class:`ArticleManufacturerLink` models.
        """
        params: dict[str, Any] = {
            "articleId": article_id,
            "linkingTargetType": linking_target_type.value,
        }
        _optional_int_param(params, "articleLinkId", article_link_id)
        _optional_str_param(params, "country", country)
        result = self._request(
            "getArticleLinkedAllLinkingTargetManufacturer",
            params,
        )
        return self._map_results(result, ArticleManufacturerLink)


# ---------------------------------------------------------------------------
# Async service
# ---------------------------------------------------------------------------


class AsyncArticleService(AsyncBaseService):
    """Asynchronous service for TecdocToCat article search operations."""

    # ------------------------------------------------------------------
    # search_articles (Phase 1 — unchanged)
    # ------------------------------------------------------------------

    async def search_articles(
        self,
        article_number: str,
        *,
        number_type: str | None = None,
        search_exact: bool = False,
        brand_id: int | None = None,
        generic_article_id: int | None = None,
    ) -> list[ArticleSummary]:
        """Search articles by number. Returns matching article summaries.

        Args:
            article_number: Article number to search for (e.g. OEM or supplier number).
            number_type: Type of article number (0-12).
            search_exact: If ``True``, perform an exact match.
            brand_id: Optional brand ID filter (maps to ``brandNo``).
            generic_article_id: Optional generic article ID filter.

        Returns:
            List of :class:`ArticleSummary` models.
        """
        params: dict[str, Any] = {"articleNumber": article_number}
        if number_type is not None:
            params["numberType"] = number_type
        if search_exact:
            params["searchExact"] = search_exact
        if brand_id is not None:
            params["brandId"] = brand_id
        if generic_article_id is not None:
            params["genericArticleId"] = generic_article_id
        result = await self._request(
            "getArticleDirectSearchAllNumbersWithState",
            params,
        )
        return self._map_results(result, ArticleSummary)

    # ------------------------------------------------------------------
    # get_articles
    # ------------------------------------------------------------------

    async def get_articles(
        self,
        *,
        article_number: str | None = None,
        mfr_id: int | None = None,
        generic_article_id: int | None = None,
        number_type: str | None = None,
        search_exact: bool | None = None,
        brand_id: int | None = None,
        lang: str | None = None,
        page: int | None = None,
        per_page: int | None = None,
        include_flags: list[ArticleIncludeFlag] | None = None,
    ) -> ArticleSearchResult:
        """Search articles with full detail flags and pagination (async).

        Args:
            article_number: Optional article number search.
            mfr_id: Optional manufacturer ID filter.
            generic_article_id: Optional generic article type filter.
            number_type: Type of article number (0-12).
            search_exact: Exact match flag.
            brand_id: Optional brand ID filter.
            lang: Optional language override.
            page: Page number (1-indexed).
            per_page: Results per page.
            include_flags: List of :class:`ArticleIncludeFlag` values.

        Returns:
            :class:`ArticleSearchResult` with parsed articles and pagination metadata.
        """
        params: dict[str, Any] = {**_serialize_flags(include_flags)}
        _optional_str_param(params, "articleNumber", article_number)
        _optional_int_param(params, "mfrId", mfr_id)
        _optional_int_param(params, "genericArticleId", generic_article_id)
        _optional_str_param(params, "numberType", number_type)
        _optional_bool_param(params, "searchExact", value=search_exact)
        _optional_int_param(params, "brandId", brand_id)
        _optional_str_param(params, "lang", lang)
        _optional_int_param(params, "page", page)
        _optional_int_param(params, "perPage", per_page)
        raw_items, raw_response = await self._request_raw("getArticles", params)
        return ArticleSearchResult(
            articles=[ArticleRecord(**item) for item in raw_items],
            totalMatchingArticles=raw_response.get("totalMatchingArticles"),
            maxAllowedPage=raw_response.get("maxAllowedPage"),
        )

    # ------------------------------------------------------------------
    # get_assigned_articles
    # ------------------------------------------------------------------

    async def get_assigned_articles(
        self,
        article_id_pairs: list[tuple[int, int]],
        *,
        linking_target_id: int | None = None,
        linking_target_type: str | None = None,
        mode: ArticleDetailMode = ArticleDetailMode.OVERVIEW,
        include_flags: list[ArticleIncludeFlag] | None = None,
    ) -> list[ArticleRecord]:
        """Get articles assigned to vehicles (async).

        Args:
            article_id_pairs: List of ``(car_id, article_id)`` pairs.
            linking_target_id: Optional linking target ID filter.
            linking_target_type: Optional linking target type.
            mode: ``overview`` or ``detail``.
            include_flags: List of :class:`ArticleIncludeFlag` (detail mode only).

        Returns:
            List of :class:`ArticleRecord` models.
        """
        params: dict[str, Any] = {
            "articleIdPairs": build_array_param(
                [{"carId": cid, "articleId": aid} for cid, aid in article_id_pairs],
            ),
        }
        _optional_int_param(params, "linkingTargetId", linking_target_id)
        _optional_str_param(params, "linkingTargetType", linking_target_type)
        if mode == ArticleDetailMode.DETAIL and include_flags:
            params.update(_serialize_flags(include_flags))
        result = await self._request("getAssignedArticlesByIds6", params)
        return self._map_results(result, ArticleRecord)

    # ------------------------------------------------------------------
    # get_direct_articles
    # ------------------------------------------------------------------

    async def get_direct_articles(
        self,
        article_ids: list[int],
        *,
        include_flags: list[ArticleIncludeFlag] | None = None,
    ) -> list[ArticleRecord]:
        """Get articles by their direct IDs (async, auto batch split).

        Args:
            article_ids: List of article IDs (any length, auto-split at 25).
            include_flags: List of :class:`ArticleIncludeFlag` values.

        Returns:
            List of :class:`ArticleRecord` models.
        """
        all_results: list[ArticleRecord] = []
        for batch in split_batch(article_ids, chunk_size=25):
            params: dict[str, Any] = {
                "articleIds": build_array_param(batch),
                **_serialize_flags(include_flags),
            }
            result = await self._request("getDirectArticlesByIds6", params)
            all_results.extend(self._map_results(result, ArticleRecord))
        return all_results

    # ------------------------------------------------------------------
    # get_article_part_list
    # ------------------------------------------------------------------

    async def get_article_part_list(
        self,
        article_id: int,
        *,
        article_link_id: int | None = None,
    ) -> list[PartsListRecord]:
        """Get the assembly part list for an article (async).

        Args:
            article_id: The article ID.
            article_link_id: Optional article link ID filter.

        Returns:
            List of :class:`PartsListRecord` models.
        """
        params: dict[str, Any] = {"articleId": article_id}
        _optional_int_param(params, "articleLinkId", article_link_id)
        result = await self._request("getArticlePartList", params)
        return self._map_results(result, PartsListRecord)

    # ------------------------------------------------------------------
    # get_article_accessory_list4
    # ------------------------------------------------------------------

    async def get_article_accessory_list(
        self,
        article_id: int,
        *,
        article_link_id: int | None = None,
    ) -> list[AccessoryListRecord]:
        """Get the accessory list for an article (async).

        Args:
            article_id: The article ID.
            article_link_id: Optional article link ID filter.

        Returns:
            List of :class:`AccessoryListRecord` models.
        """
        params: dict[str, Any] = {"articleId": article_id}
        _optional_int_param(params, "articleLinkId", article_link_id)
        result = await self._request("getArticleAccessoryList4", params)
        return self._map_results(result, AccessoryListRecord)

    # ------------------------------------------------------------------
    # get_article_linkages
    # ------------------------------------------------------------------

    async def get_article_linkages(
        self,
        article_id: int,
        linking_target_type: str,
        *,
        article_link_id: int | None = None,
        page: int | None = None,
        per_page: int | None = None,
        variant: int = 3,
    ) -> ArticleSearchResult:
        """Get article-to-linkage-target linkages, v3 or v4 (async).

        Args:
            article_id: The article ID.
            linking_target_type: The linkage target type.
            article_link_id: Optional article link ID filter.
            page: Optional page number.
            per_page: Optional results per page.
            variant: API variant (``3`` or ``4``).

        Returns:
            :class:`ArticleSearchResult` with linkage records and pagination metadata.
        """
        method_name = f"getArticleLinkedAllLinkingTarget{variant}"
        params: dict[str, Any] = {
            "articleId": article_id,
            "linkingTargetType": linking_target_type,
        }
        _optional_int_param(params, "articleLinkId", article_link_id)
        _optional_int_param(params, "page", page)
        _optional_int_param(params, "perPage", per_page)
        raw_items, raw_response = await self._request_raw(method_name, params)
        return ArticleSearchResult(
            articles=[ArticleRecord(**{**item, "linkages": [item]}) for item in raw_items],
            totalMatchingArticles=raw_response.get("totalMatchingArticles"),
            maxAllowedPage=raw_response.get("maxAllowedPage"),
        )

    # ------------------------------------------------------------------
    # getLinkedArticles
    # ------------------------------------------------------------------

    async def get_linked_articles(
        self,
        article_id: int,
        *,
        linking_target_id: int | None = None,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        article_link_id: int | None = None,
        page: int | None = None,
        per_page: int | None = None,
    ) -> ArticleSearchResult:
        """Get articles linked to the given article (async)."""
        params: dict[str, Any] = {
            "articleId": article_id,
            "linkingTargetType": linking_target_type.value,
        }
        _optional_int_param(params, "articleLinkId", article_link_id)
        _optional_int_param(params, "linkingTargetId", linking_target_id)
        _optional_int_param(params, "page", page)
        _optional_int_param(params, "perPage", per_page)
        raw_items, raw_response = await self._request_raw("getLinkedArticles", params)
        return ArticleSearchResult(
            articles=[ArticleRecord(**item) for item in raw_items],
            totalMatchingArticles=raw_response.get("totalMatchingArticles"),
            maxAllowedPage=raw_response.get("maxAllowedPage"),
        )

    # ------------------------------------------------------------------
    # getLinkedBrands
    # ------------------------------------------------------------------

    async def get_linked_brands(
        self,
        article_id: int,
        *,
        linking_target_id: int | None = None,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
    ) -> list[dict[str, Any]]:
        """Get brands linked to an article (async)."""
        params: dict[str, Any] = {
            "articleId": article_id,
            "linkingTargetType": linking_target_type.value,
        }
        _optional_int_param(params, "linkingTargetId", linking_target_id)
        return await self._request("getLinkedBrands", params)

    # ------------------------------------------------------------------
    # getGenericArticles
    # ------------------------------------------------------------------

    async def get_generic_articles(
        self,
        *,
        assembly_group_node_id: int,
        linking_target_id: int,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        country: str | None = None,
    ) -> list[GenericArticle]:
        """Get generic articles for an assembly group node (async)."""
        params: dict[str, Any] = {
            "assemblyGroupNodeId": assembly_group_node_id,
            "linkingTargetId": linking_target_id,
            "linkingTargetType": linking_target_type.value,
        }
        _optional_str_param(params, "country", country)
        result = await self._request("getGenericArticles", params)
        return self._map_results(result, GenericArticle)

    # ------------------------------------------------------------------
    # getGenericArticlesByManufacturer6
    # ------------------------------------------------------------------

    async def get_generic_articles_by_manufacturer(
        self,
        *,
        assembly_group_node_id: int,
        manu_id: int,
        linking_target_id: int,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        country: str | None = None,
    ) -> list[GenericArticle]:
        """Get generic articles filtered by manufacturer (async)."""
        params: dict[str, Any] = {
            "assemblyGroupNodeId": assembly_group_node_id,
            "manuId": manu_id,
            "linkingTargetId": linking_target_id,
            "linkingTargetType": linking_target_type.value,
        }
        _optional_str_param(params, "country", country)
        result = await self._request("getGenericArticlesByManufacturer6", params)
        return self._map_results(result, GenericArticle)

    # ------------------------------------------------------------------
    # getArticleLinkedAllLinkingTargetsByIds3
    # ------------------------------------------------------------------

    async def get_article_linked_targets_by_ids(
        self,
        article_ids: list[int],
        *,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        page: int | None = None,
        per_page: int | None = None,
    ) -> ArticleSearchResult:
        """Get linkage targets for multiple articles by IDs (async)."""
        params: dict[str, Any] = {
            "articleIds": build_array_param(article_ids),
            "linkingTargetType": linking_target_type.value,
        }
        _optional_int_param(params, "page", page)
        _optional_int_param(params, "perPage", per_page)
        raw_items, raw_response = await self._request_raw(
            "getArticleLinkedAllLinkingTargetsByIds3",
            params,
        )
        return ArticleSearchResult(
            articles=[ArticleRecord(**{**item, "linkages": [item]}) for item in raw_items],
            totalMatchingArticles=raw_response.get("totalMatchingArticles"),
            maxAllowedPage=raw_response.get("maxAllowedPage"),
        )

    # ------------------------------------------------------------------
    # getArticleLinkedAllLinkingTargetManufacturer
    # ------------------------------------------------------------------

    async def get_article_linked_manufacturers(
        self,
        *,
        article_id: int,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        article_link_id: int | None = None,
        country: str | None = None,
    ) -> list[ArticleManufacturerLink]:
        """Get linked manufacturers for an article (async)."""
        params: dict[str, Any] = {
            "articleId": article_id,
            "linkingTargetType": linking_target_type.value,
        }
        _optional_int_param(params, "articleLinkId", article_link_id)
        _optional_str_param(params, "country", country)
        result = await self._request(
            "getArticleLinkedAllLinkingTargetManufacturer",
            params,
        )
        return self._map_results(result, ArticleManufacturerLink)
