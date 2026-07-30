"""Tests for ArticleService — all 6 new operations, sync + async."""

from __future__ import annotations

import json
from typing import Any

import pytest

from tecdoc_client.enums import ArticleDetailMode, ArticleIncludeFlag, LinkageTargetType
from tecdoc_client.exceptions import TecdocAPIError, TecdocAuthError
from tecdoc_client.models.article import (
    AccessoryListRecord,
    ArticleManufacturerLink,
    ArticleRecord,
    ArticleSearchResult,
    PartsListRecord,
)
from tecdoc_client.models.catalog import GenericArticle
from tecdoc_client.services.article_service import (
    ArticleService,
    AsyncArticleService,
    _serialize_flags,
)
from tecdoc_client.utils import split_batch


@pytest.fixture
def article_svc_kwargs(base_service_kwargs: dict[str, Any]) -> dict[str, Any]:
    """Default kwargs for constructing ArticleService / AsyncArticleService."""
    return base_service_kwargs


# ===================================================================
# Unit: split_batch (Phase 4, Task 4.1)
# ===================================================================


class TestSplitBatch:
    """Unit tests for the batch-splitting utility."""

    def test_exact_multiple(self) -> None:
        chunks = split_batch(list(range(50)), chunk_size=25)
        assert len(chunks) == 2
        assert len(chunks[0]) == 25
        assert len(chunks[1]) == 25

    def test_boundary_26(self) -> None:
        chunks = split_batch(list(range(26)), chunk_size=25)
        assert len(chunks) == 2
        assert len(chunks[0]) == 25
        assert len(chunks[1]) == 1

    def test_exactly_25(self) -> None:
        chunks = split_batch(list(range(25)), chunk_size=25)
        assert len(chunks) == 1
        assert len(chunks[0]) == 25

    def test_exactly_24(self) -> None:
        chunks = split_batch(list(range(24)), chunk_size=25)
        assert len(chunks) == 1
        assert len(chunks[0]) == 24

    def test_empty_list(self) -> None:
        chunks = split_batch([], chunk_size=25)
        assert chunks == []

    def test_single_item(self) -> None:
        chunks = split_batch([42], chunk_size=25)
        assert chunks == [[42]]

    def test_100_items(self) -> None:
        chunks = split_batch(list(range(100)), chunk_size=25)
        assert len(chunks) == 4
        assert all(len(c) == 25 for c in chunks)

    def test_custom_chunk_size(self) -> None:
        chunks = split_batch(list(range(10)), chunk_size=3)
        assert len(chunks) == 4
        assert chunks[0] == [0, 1, 2]
        assert chunks[3] == [9]


# ===================================================================
# Unit: flag serialization (Phase 4, Task 4.1)
# ===================================================================


class TestFlagSerialization:
    """Unit tests for ArticleIncludeFlag serialization."""

    def test_single_flag(self) -> None:
        result = _serialize_flags([ArticleIncludeFlag.INCLUDE_PRICES])
        assert result == {"includePrices": True}

    def test_multiple_flags(self) -> None:
        result = _serialize_flags(
            [
                ArticleIncludeFlag.INCLUDE_PRICES,
                ArticleIncludeFlag.INCLUDE_DOCUMENTS,
                ArticleIncludeFlag.INCLUDE_OE_NUMBERS,
            ]
        )
        assert result == {
            "includePrices": True,
            "includeDocuments": True,
            "includeOENumbers": True,
        }

    def test_none_returns_empty(self) -> None:
        assert _serialize_flags(None) == {}

    def test_empty_list_returns_empty(self) -> None:
        assert _serialize_flags([]) == {}

    def test_flag_value_is_camel_case(self) -> None:
        assert ArticleIncludeFlag.INCLUDE_CRITERIA.value == "includeCriteria"
        assert ArticleIncludeFlag.INCLUDE_LINKAGES.value == "includeLinkages"
        assert ArticleIncludeFlag.INCLUDE_PARTS_LIST.value == "includePartsList"
        assert ArticleIncludeFlag.INCLUDE_BASIC_DATA.value == "includeBasicData"


# ===================================================================
# Sync: get_articles
# ===================================================================


class TestGetArticles:
    def test_returns_search_result_with_pagination(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "articles": [
                    {"articleId": 1, "articleNumber": "BP-100", "mfrName": "Bosch"},
                    {"articleId": 2, "articleNumber": "BP-200", "mfrName": "Bosch"},
                ],
                "totalMatchingArticles": 42,
                "maxAllowedPage": 5,
                "status": 200,
            },
        )

        svc = ArticleService(**article_svc_kwargs)
        result = svc.get_articles(
            include_flags=[ArticleIncludeFlag.INCLUDE_PRICES],
            page=1,
            per_page=10,
        )

        assert isinstance(result, ArticleSearchResult)
        assert isinstance(result.articles[0], ArticleRecord)
        assert result.total_matching_articles == 42
        assert result.max_allowed_page == 5

    def test_sends_include_flags_as_booleans(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"articles": [], "status": 200},
        )

        svc = ArticleService(**article_svc_kwargs)
        svc.get_articles(
            include_flags=[ArticleIncludeFlag.INCLUDE_PRICES, ArticleIncludeFlag.INCLUDE_DOCUMENTS],
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getArticles"]
        assert inner["includePrices"] is True
        assert inner["includeDocuments"] is True

    def test_sends_search_criteria(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"articles": [], "status": 200},
        )

        svc = ArticleService(**article_svc_kwargs)
        svc.get_articles(article_number="BP-100", mfr_id=14, generic_article_id=300)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getArticles"]
        assert inner["articleNumber"] == "BP-100"
        assert inner["mfrId"] == 14
        assert inner["genericArticleId"] == 300

    def test_sends_pagination(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"articles": [], "status": 200},
        )

        svc = ArticleService(**article_svc_kwargs)
        svc.get_articles(page=2, per_page=20)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getArticles"]
        assert inner["page"] == 2
        assert inner["perPage"] == 20

    def test_empty_articles_list(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"articles": [], "status": 200},
        )

        svc = ArticleService(**article_svc_kwargs)
        result = svc.get_articles()

        assert isinstance(result, ArticleSearchResult)
        assert result.articles == []
        assert result.total_matching_articles is None
        assert result.max_allowed_page is None

    def test_nested_data_parsing(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "articles": [
                    {
                        "articleId": 1,
                        "articleNumber": "BP-100",
                        "mfrName": "Bosch",
                        "prices": [
                            {"price": 49.99, "currency": "EUR", "priceType": "retail"},
                        ],
                        "documents": [
                            {"documentId": 100, "documentName": "Spec Sheet"},
                        ],
                        "oemNumbers": [
                            {"oeNumber": "OE-123", "mfrName": "BMW"},
                        ],
                    },
                ],
                "status": 200,
            },
        )

        svc = ArticleService(**article_svc_kwargs)
        result = svc.get_articles(
            include_flags=[
                ArticleIncludeFlag.INCLUDE_PRICES,
                ArticleIncludeFlag.INCLUDE_DOCUMENTS,
                ArticleIncludeFlag.INCLUDE_OE_NUMBERS,
            ],
        )

        article = result.articles[0]
        assert article.prices is not None
        assert len(article.prices) == 1
        assert article.prices[0].price == 49.99
        assert article.prices[0].currency == "EUR"
        assert article.documents is not None
        assert article.documents[0].document_name == "Spec Sheet"
        assert article.oem_numbers is not None
        assert article.oem_numbers[0].oe_number == "OE-123"

    def test_auth_error(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        svc = ArticleService(**article_svc_kwargs)
        with pytest.raises(TecdocAuthError):
            svc.get_articles()

    def test_body_status_error(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            status_code=200,
            json={"status": 400, "statusText": "Bad request"},
        )

        svc = ArticleService(**article_svc_kwargs)
        with pytest.raises(TecdocAPIError, match="Bad request"):
            svc.get_articles()


# ===================================================================
# Sync: get_assigned_articles
# ===================================================================


class TestGetAssignedArticles:
    def test_overview_mode_returns_basic_articles(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"articleId": 1, "articleNumber": "BP-100", "mfrName": "Bosch"},
                    ],
                },
                "status": 200,
            },
        )

        svc = ArticleService(**article_svc_kwargs)
        result = svc.get_assigned_articles(
            article_id_pairs=[(100, 200)],
            mode=ArticleDetailMode.OVERVIEW,
        )

        assert len(result) == 1
        assert isinstance(result[0], ArticleRecord)
        assert result[0].article_id == 1

    def test_overview_mode_skips_include_flags(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ArticleService(**article_svc_kwargs)
        svc.get_assigned_articles(
            article_id_pairs=[(100, 200)],
            mode=ArticleDetailMode.OVERVIEW,
            include_flags=[ArticleIncludeFlag.INCLUDE_PRICES],
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getAssignedArticlesByIds6"]
        assert "includePrices" not in inner

    def test_detail_mode_includes_flags(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ArticleService(**article_svc_kwargs)
        svc.get_assigned_articles(
            article_id_pairs=[(100, 200)],
            mode=ArticleDetailMode.DETAIL,
            include_flags=[ArticleIncludeFlag.INCLUDE_CRITERIA],
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getAssignedArticlesByIds6"]
        assert inner["includeCriteria"] is True

    def test_article_id_pairs_wrapping(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ArticleService(**article_svc_kwargs)
        svc.get_assigned_articles(
            article_id_pairs=[(100, 200), (300, 400)],
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getAssignedArticlesByIds6"]
        assert inner["articleIdPairs"] == {
            "array": [
                {"carId": 100, "articleId": 200},
                {"carId": 300, "articleId": 400},
            ],
        }

    def test_empty_pairs_returns_empty_list(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ArticleService(**article_svc_kwargs)
        result = svc.get_assigned_articles(article_id_pairs=[])
        assert result == []

    def test_with_linking_target_params(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ArticleService(**article_svc_kwargs)
        svc.get_assigned_articles(
            article_id_pairs=[(100, 200)],
            linking_target_id=5,
            linking_target_type="P",
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getAssignedArticlesByIds6"]
        assert inner["linkingTargetId"] == 5
        assert inner["linkingTargetType"] == "P"


# ===================================================================
# Sync: get_direct_articles
# ===================================================================


class TestGetDirectArticles:
    def test_returns_article_list(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"articleId": 1, "articleNumber": "A1", "mfrName": "Bosch"},
                        {"articleId": 2, "articleNumber": "A2", "mfrName": "Bosch"},
                    ],
                },
                "status": 200,
            },
        )

        svc = ArticleService(**article_svc_kwargs)
        result = svc.get_direct_articles(article_ids=[1, 2])

        assert len(result) == 2
        assert isinstance(result[0], ArticleRecord)
        assert result[0].article_id == 1
        assert result[1].article_id == 2

    def test_splits_26_ids_into_two_batches(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        # Batch 1: 25 IDs (1-25), Batch 2: 1 ID (26)
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [{"articleId": i, "articleNumber": f"A{i}"} for i in range(1, 26)],
                },
                "status": 200,
            },
        )
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [{"articleId": 26, "articleNumber": "A26"}],
                },
                "status": 200,
            },
        )

        svc = ArticleService(**article_svc_kwargs)
        result = svc.get_direct_articles(article_ids=list(range(1, 27)))

        assert len(result) == 26

    def test_exactly_25_ids_makes_one_call(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ArticleService(**article_svc_kwargs)
        svc.get_direct_articles(article_ids=list(range(1, 26)))

        # httpx_mock tracks all requests; with one response registered,
        # a second call would fail if the service tried to make a second request
        requests = httpx_mock.get_requests()
        assert len(requests) == 1

    def test_24_ids_makes_one_call(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ArticleService(**article_svc_kwargs)
        svc.get_direct_articles(article_ids=list(range(1, 25)))

        requests = httpx_mock.get_requests()
        assert len(requests) == 1

    def test_50_ids_makes_two_calls(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ArticleService(**article_svc_kwargs)
        svc.get_direct_articles(article_ids=list(range(1, 51)))

        requests = httpx_mock.get_requests()
        assert len(requests) == 2

    def test_article_ids_wrapped_in_array(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ArticleService(**article_svc_kwargs)
        svc.get_direct_articles(article_ids=[10, 20, 30])

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getDirectArticlesByIds6"]
        assert inner["articleIds"] == {"array": [10, 20, 30]}

    def test_include_flags_sent(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ArticleService(**article_svc_kwargs)
        svc.get_direct_articles(
            article_ids=[1],
            include_flags=[ArticleIncludeFlag.INCLUDE_BASIC_DATA],
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getDirectArticlesByIds6"]
        assert inner["includeBasicData"] is True


# ===================================================================
# Sync: get_article_part_list
# ===================================================================


class TestGetArticlePartList:
    def test_returns_parts_list(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"partId": 1, "partName": "Brake Pad", "quantity": 4},
                    ],
                },
                "status": 200,
            },
        )

        svc = ArticleService(**article_svc_kwargs)
        result = svc.get_article_part_list(article_id=100, article_link_id=200)

        assert len(result) == 1
        assert isinstance(result[0], PartsListRecord)
        assert result[0].part_id == 1
        assert result[0].part_name == "Brake Pad"
        assert result[0].quantity == 4

    def test_sends_article_id_and_link_id(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ArticleService(**article_svc_kwargs)
        svc.get_article_part_list(article_id=100, article_link_id=200)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getArticlePartList"]
        assert inner["articleId"] == 100
        assert inner["articleLinkId"] == 200

    def test_empty_result(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ArticleService(**article_svc_kwargs)
        result = svc.get_article_part_list(article_id=100)
        assert result == []


# ===================================================================
# Sync: get_article_accessory_list
# ===================================================================


class TestGetArticleAccessoryList:
    def test_returns_accessory_list(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "accessoryId": 10,
                            "accessoryName": "Mounting Kit",
                            "accessoryNumber": "MK-001",
                        },
                    ],
                },
                "status": 200,
            },
        )

        svc = ArticleService(**article_svc_kwargs)
        result = svc.get_article_accessory_list(article_id=100, article_link_id=200)

        assert len(result) == 1
        assert isinstance(result[0], AccessoryListRecord)
        assert result[0].accessory_id == 10
        assert result[0].accessory_name == "Mounting Kit"

    def test_sends_article_id(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ArticleService(**article_svc_kwargs)
        svc.get_article_accessory_list(article_id=100, article_link_id=200)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getArticleAccessoryList4"]
        assert inner["articleId"] == 100
        assert inner["articleLinkId"] == 200


# ===================================================================
# Sync: get_article_linkages
# ===================================================================


class TestGetArticleLinkages:
    def test_v3_returns_search_result(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "articleId": 1,
                            "linkingTargetId": 500,
                            "linkingTargetType": "P",
                        },
                    ],
                },
                "totalMatchingArticles": 10,
                "maxAllowedPage": 2,
                "status": 200,
            },
        )

        svc = ArticleService(**article_svc_kwargs)
        result = svc.get_article_linkages(
            article_id=100,
            linking_target_type="P",
            variant=3,
        )

        assert isinstance(result, ArticleSearchResult)
        assert len(result.articles) == 1
        assert result.total_matching_articles == 10
        assert result.max_allowed_page == 2

    def test_v4_uses_correct_method(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ArticleService(**article_svc_kwargs)
        svc.get_article_linkages(
            article_id=100,
            linking_target_type="P",
            variant=4,
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert "getArticleLinkedAllLinkingTarget4" in body

    def test_pagination_params(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ArticleService(**article_svc_kwargs)
        svc.get_article_linkages(
            article_id=100,
            linking_target_type="P",
            page=2,
            per_page=10,
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getArticleLinkedAllLinkingTarget3"]
        assert inner["page"] == 2
        assert inner["perPage"] == 10


# ===================================================================
# Async: get_articles
# ===================================================================


class TestAsyncGetArticles:
    @pytest.mark.asyncio
    async def test_returns_search_result(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "articles": [
                    {"articleId": 1, "articleNumber": "A1"},
                ],
                "totalMatchingArticles": 1,
                "maxAllowedPage": 1,
                "status": 200,
            },
        )

        async with AsyncArticleService(**article_svc_kwargs) as svc:
            result = await svc.get_articles(
                include_flags=[ArticleIncludeFlag.INCLUDE_PRICES],
                page=1,
            )

        assert isinstance(result, ArticleSearchResult)
        assert result.total_matching_articles == 1

    @pytest.mark.asyncio
    async def test_empty_articles_list(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"articles": [], "status": 200},
        )

        async with AsyncArticleService(**article_svc_kwargs) as svc:
            result = await svc.get_articles()

        assert result.articles == []

    @pytest.mark.asyncio
    async def test_auth_error(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(status_code=401, json={"status": 401})

        async with AsyncArticleService(**article_svc_kwargs) as svc:
            with pytest.raises(TecdocAuthError):
                await svc.get_articles()


# ===================================================================
# Async: get_direct_articles
# ===================================================================


class TestAsyncGetDirectArticles:
    @pytest.mark.asyncio
    async def test_returns_article_list(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {"array": [{"articleId": 1, "articleNumber": "A1"}]},
                "status": 200,
            },
        )

        async with AsyncArticleService(**article_svc_kwargs) as svc:
            result = await svc.get_direct_articles(article_ids=[1])

        assert len(result) == 1
        assert isinstance(result[0], ArticleRecord)
        assert result[0].article_id == 1

    @pytest.mark.asyncio
    async def test_batch_splitting_26_ids(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [{"articleId": i, "articleNumber": f"A{i}"} for i in range(1, 26)],
                },
                "status": 200,
            },
        )
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [{"articleId": 26, "articleNumber": "A26"}],
                },
                "status": 200,
            },
        )

        async with AsyncArticleService(**article_svc_kwargs) as svc:
            result = await svc.get_direct_articles(article_ids=list(range(1, 27)))

        assert len(result) == 26


# ===================================================================
# Search articles stub preserved (Phase 1 unchanged)
# ===================================================================


class TestSearchArticlesPreserved:
    """Verify the Phase 1 stub still works after Phase 2 additions."""

    def test_search_articles_still_works(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"articleId": 123, "articleNumber": "BP-100", "brandName": "Bosch"},
                    ],
                },
                "status": 200,
            },
        )

        svc = ArticleService(**article_svc_kwargs)
        result = svc.search_articles(article_number="BP-100")

        assert len(result) == 1
        assert result[0].article_id == 123
        assert result[0].article_number == "BP-100"


# ===================================================================
# New: get_linked_articles
# ===================================================================


class TestGetLinkedArticles:
    def test_returns_article_search_result(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "articles": [
                    {"articleId": 200, "articleNumber": "BP-200"},
                ],
                "totalMatchingArticles": 1,
                "status": 200,
            },
        )

        svc = ArticleService(**article_svc_kwargs)
        result = svc.get_linked_articles(article_id=100)

        assert isinstance(result, ArticleSearchResult)
        assert len(result.articles) == 1
        assert result.articles[0].article_id == 200

    def test_passes_linking_target_params(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"articles": [], "status": 200},
        )

        svc = ArticleService(**article_svc_kwargs)
        svc.get_linked_articles(
            article_id=100,
            linking_target_id=500,
            linking_target_type=LinkageTargetType.MOTOR,
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getLinkedArticles"]
        assert inner["articleId"] == 100
        assert inner["linkingTargetId"] == 500
        assert inner["linkingTargetType"] == "M"

    @pytest.mark.asyncio
    async def test_async_returns_result(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "articles": [
                    {"articleId": 200, "articleNumber": "BP-200"},
                ],
                "status": 200,
            },
        )

        async with AsyncArticleService(**article_svc_kwargs) as svc:
            result = await svc.get_linked_articles(article_id=100)

        assert len(result.articles) == 1


# ===================================================================
# New: get_linked_brands
# ===================================================================


class TestGetLinkedBrands:
    def test_returns_raw_dicts(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"brandNo": 1, "brandName": "Bosch"},
                    ],
                },
                "status": 200,
            },
        )

        svc = ArticleService(**article_svc_kwargs)
        result = svc.get_linked_brands(article_id=100)

        assert len(result) == 1
        assert result[0]["brandName"] == "Bosch"

    @pytest.mark.asyncio
    async def test_async_returns_raw_dicts(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"brandNo": 1, "brandName": "Bosch"},
                    ],
                },
                "status": 200,
            },
        )

        async with AsyncArticleService(**article_svc_kwargs) as svc:
            result = await svc.get_linked_brands(article_id=100)

        assert len(result) == 1


# ===================================================================
# New: get_generic_articles
# ===================================================================


class TestGetGenericArticles:
    def test_returns_generic_articles(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"genericArticleId": 10, "articleNormName": "Oil Filter"},
                        {"genericArticleId": 11, "articleNormName": "Air Filter"},
                    ],
                },
                "status": 200,
            },
        )

        svc = ArticleService(**article_svc_kwargs)
        result = svc.get_generic_articles(
            assembly_group_node_id=100,
            linking_target_id=500,
        )

        assert len(result) == 2
        assert isinstance(result[0], GenericArticle)
        assert result[0].generic_article_id == 10

    def test_passes_required_params(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ArticleService(**article_svc_kwargs)
        svc.get_generic_articles(
            assembly_group_node_id=100,
            linking_target_id=500,
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getGenericArticles"]
        assert inner["assemblyGroupNodeId"] == 100
        assert inner["linkingTargetId"] == 500

    @pytest.mark.asyncio
    async def test_async_returns_generic_articles(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"genericArticleId": 10, "articleNormName": "Oil Filter"},
                    ],
                },
                "status": 200,
            },
        )

        async with AsyncArticleService(**article_svc_kwargs) as svc:
            result = await svc.get_generic_articles(
                assembly_group_node_id=100,
                linking_target_id=500,
            )

        assert len(result) == 1
        assert isinstance(result[0], GenericArticle)


# ===================================================================
# New: get_generic_articles_by_manufacturer
# ===================================================================


class TestGetGenericArticlesByManufacturer:
    def test_returns_generic_articles(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"genericArticleId": 20, "articleNormName": "Brake Pad"},
                    ],
                },
                "status": 200,
            },
        )

        svc = ArticleService(**article_svc_kwargs)
        result = svc.get_generic_articles_by_manufacturer(
            assembly_group_node_id=100,
            manu_id=5,
            linking_target_id=500,
        )

        assert len(result) == 1
        assert isinstance(result[0], GenericArticle)
        assert result[0].generic_article_id == 20

    def test_includes_manu_id(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ArticleService(**article_svc_kwargs)
        svc.get_generic_articles_by_manufacturer(
            assembly_group_node_id=100,
            manu_id=5,
            linking_target_id=500,
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getGenericArticlesByManufacturer6"]
        assert inner["manuId"] == 5

    @pytest.mark.asyncio
    async def test_async_returns_articles(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"genericArticleId": 20, "articleNormName": "Brake Pad"},
                    ],
                },
                "status": 200,
            },
        )

        async with AsyncArticleService(**article_svc_kwargs) as svc:
            result = await svc.get_generic_articles_by_manufacturer(
                assembly_group_node_id=100,
                manu_id=5,
                linking_target_id=500,
            )

        assert len(result) == 1


# ===================================================================
# New: get_article_linked_targets_by_ids
# ===================================================================


class TestGetArticleLinkedTargetsByIds:
    def test_returns_search_result(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "articles": [
                    {
                        "articleLinkId": 10,
                        "linkingTargetId": 100,
                        "linkingTargetType": "P",
                    },
                ],
                "status": 200,
            },
        )

        svc = ArticleService(**article_svc_kwargs)
        result = svc.get_article_linked_targets_by_ids(article_ids=[1, 2, 3])

        assert isinstance(result, ArticleSearchResult)
        assert len(result.articles) == 1

    def test_article_ids_array_param(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"articles": [], "status": 200},
        )

        svc = ArticleService(**article_svc_kwargs)
        svc.get_article_linked_targets_by_ids(article_ids=[1, 2, 3])

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getArticleLinkedAllLinkingTargetsByIds3"]
        assert inner["articleIds"] == {"array": [1, 2, 3]}

    @pytest.mark.asyncio
    async def test_async_returns_result(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"articles": [], "status": 200},
        )

        async with AsyncArticleService(**article_svc_kwargs) as svc:
            result = await svc.get_article_linked_targets_by_ids(article_ids=[1, 2])

        assert isinstance(result, ArticleSearchResult)


# ===================================================================
# New: get_article_linked_manufacturers
# ===================================================================


class TestGetArticleLinkedManufacturers:
    def test_returns_manufacturer_links(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "articleLinkId": 10,
                            "linkedManufacturerId": 5,
                            "linkedManufacturerName": "Bosch",
                            "linkingTargetType": "P",
                        },
                    ],
                },
                "status": 200,
            },
        )

        svc = ArticleService(**article_svc_kwargs)
        result = svc.get_article_linked_manufacturers(article_id=100)

        assert len(result) == 1
        assert isinstance(result[0], ArticleManufacturerLink)
        assert result[0].linked_manufacturer_id == 5
        assert result[0].linked_manufacturer_name == "Bosch"

    def test_passes_article_link_id(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = ArticleService(**article_svc_kwargs)
        svc.get_article_linked_manufacturers(
            article_id=100,
            article_link_id=50,
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getArticleLinkedAllLinkingTargetManufacturer"]
        assert inner["articleLinkId"] == 50

    @pytest.mark.asyncio
    async def test_async_returns_links(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"articleLinkId": 10, "linkedManufacturerId": 5},
                    ],
                },
                "status": 200,
            },
        )

        async with AsyncArticleService(**article_svc_kwargs) as svc:
            result = await svc.get_article_linked_manufacturers(article_id=100)

        assert len(result) == 1
        assert isinstance(result[0], ArticleManufacturerLink)

    @pytest.mark.asyncio
    async def test_async_search_articles_still_works(
        self,
        httpx_mock: Any,
        article_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"articleId": 123, "articleNumber": "BP-100", "brandName": "Bosch"},
                    ],
                },
                "status": 200,
            },
        )

        async with AsyncArticleService(**article_svc_kwargs) as svc:
            result = await svc.search_articles(article_number="BP-100")

        assert len(result) == 1
        assert result[0].article_id == 123
