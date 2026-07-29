"""Article search service — stub implementation, full coverage in Phase 2."""

from __future__ import annotations

from typing import Any

from tecdoc_client.models.article import ArticleSummary
from tecdoc_client.services.base import AsyncBaseService, BaseService


class ArticleService(BaseService):
    """Synchronous service for TecdocToCat article search operations."""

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
            "getArticleDirectSearchAllNumbersWithState", params,
        )
        return self._map_results(result, ArticleSummary)


class AsyncArticleService(AsyncBaseService):
    """Asynchronous service for TecdocToCat article search operations."""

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
            "getArticleDirectSearchAllNumbersWithState", params,
        )
        return self._map_results(result, ArticleSummary)
