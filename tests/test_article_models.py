"""Model tests for all 15+ nested article types and expanded ArticleRecord."""

from __future__ import annotations

from tecdoc_client.models.article import (
    AccessoryListRecord,
    ArticleCriteria,
    ArticleDocument,
    ArticleImage,
    ArticleLinkage,
    ArticlePrice,
    ArticleRecord,
    ArticleRef,
    ArticleSearchResult,
    ArticleState,
    ArticleStatus,
    ArticleSummary,
    ArticleText,
    EANumber,
    GenericArticleRef,
    MiscArticleDataRecord,
    OENumber,
    PartsListRecord,
    SearchQueryMatch,
    TradeNumber,
    UsageNumber,
)

# ===================================================================
# ArticlePrice
# ===================================================================


class TestArticlePrice:
    def test_full(self) -> None:
        m = ArticlePrice(
            price=49.99,
            currency="EUR",
            priceType="retail",
            validFrom="2025-01-01",
            quantity=1,
            amount="49.99",
            unit="piece",
        )
        assert m.price == 49.99
        assert m.currency == "EUR"
        assert m.price_type == "retail"
        assert m.valid_from == "2025-01-01"
        assert m.quantity == 1
        assert m.amount == "49.99"
        assert m.unit == "piece"

    def test_minimal(self) -> None:
        m = ArticlePrice(price=10.0)
        assert m.price == 10.0
        assert m.currency is None

    def test_extra_allowed(self) -> None:
        m = ArticlePrice(price=1.0, futureField="yes")
        assert m.model_extra is not None
        assert m.model_extra.get("futureField") == "yes"

    def test_round_trip(self) -> None:
        original = ArticlePrice(price=49.99, currency="EUR")
        dumped = original.model_dump(by_alias=True, exclude_none=True)
        restored = ArticlePrice(**dumped)
        assert restored.price == 49.99
        assert restored.currency == "EUR"


# ===================================================================
# ArticleDocument
# ===================================================================


class TestArticleDocument:
    def test_full(self) -> None:
        m = ArticleDocument(
            documentId=100,
            documentType="PDF",
            documentName="Spec Sheet",
            documentUrl="https://example.com/doc.pdf",
        )
        assert m.document_id == 100
        assert m.document_type == "PDF"
        assert m.document_name == "Spec Sheet"
        assert m.document_url == "https://example.com/doc.pdf"

    def test_extra_allowed(self) -> None:
        m = ArticleDocument(documentId=1, extra=42)
        assert m.model_extra is not None
        assert m.model_extra.get("extra") == 42


# ===================================================================
# ArticleImage
# ===================================================================


class TestArticleImage:
    def test_full(self) -> None:
        m = ArticleImage(
            imageId=1,
            imageName="main.jpg",
            imageUrl="https://x.com/1.jpg",
            imageType="product",
            thumbnailUrl="https://x.com/1_t.jpg",
        )
        assert m.image_id == 1
        assert m.image_name == "main.jpg"
        assert m.image_url == "https://x.com/1.jpg"
        assert m.image_type == "product"
        assert m.thumbnail_url == "https://x.com/1_t.jpg"


# ===================================================================
# OENumber
# ===================================================================


class TestOENumber:
    def test_full(self) -> None:
        m = OENumber(oeNumber="OE-123", mfrName="BMW", mfrId=14, articleLinkId=5)
        assert m.oe_number == "OE-123"
        assert m.mfr_name == "BMW"
        assert m.mfr_id == 14
        assert m.article_link_id == 5


# ===================================================================
# UsageNumber
# ===================================================================


class TestUsageNumber:
    def test_full(self) -> None:
        m = UsageNumber(usageNumber="U-456", mfrName="VW", mfrId=25)
        assert m.usage_number == "U-456"
        assert m.mfr_name == "VW"
        assert m.mfr_id == 25


# ===================================================================
# ArticleRef
# ===================================================================


class TestArticleRef:
    def test_full(self) -> None:
        m = ArticleRef(
            articleId=10,
            articleNumber="X-10",
            mfrName="Bosch",
            mfrId=42,
            articleLinkId=99,
        )
        assert m.article_id == 10
        assert m.article_number == "X-10"
        assert m.mfr_name == "Bosch"
        assert m.mfr_id == 42
        assert m.article_link_id == 99

    def test_minimal(self) -> None:
        m = ArticleRef(articleId=1)
        assert m.article_id == 1
        assert m.article_number is None


# ===================================================================
# EANumber
# ===================================================================


class TestEANumber:
    def test_full(self) -> None:
        m = EANumber(eanNumber="4012345678901", articleLinkId=5)
        assert m.ean_number == "4012345678901"
        assert m.article_link_id == 5


# ===================================================================
# ArticleCriteria
# ===================================================================


class TestArticleCriteria:
    def test_full(self) -> None:
        m = ArticleCriteria(
            criterionId=1,
            criterionDescription="Length",
            criterionUnit="mm",
            criterionValue="120",
            criterionShortCode="LEN",
            criterionType="numeric",
        )
        assert m.criterion_id == 1
        assert m.criterion_description == "Length"
        assert m.criterion_unit == "mm"
        assert m.criterion_value == "120"
        assert m.criterion_short_code == "LEN"
        assert m.criterion_type == "numeric"


# ===================================================================
# ArticleLinkage
# ===================================================================


class TestArticleLinkage:
    def test_full(self) -> None:
        m = ArticleLinkage(
            linkageTargetId=500,
            linkageTargetType="P",
            articleLinkId=10,
            linkingTargetId=500,
            linkingTargetType="P",
        )
        assert m.linkage_target_id == 500
        assert m.linkage_target_type == "P"
        assert m.article_link_id == 10
        assert m.linking_target_id == 500
        assert m.linking_target_type == "P"


# ===================================================================
# PartsListRecord
# ===================================================================


class TestPartsListRecord:
    def test_full(self) -> None:
        m = PartsListRecord(
            partId=1,
            partName="Bolt",
            partNumber="B-001",
            quantity=4,
            articleId=100,
            articleLinkId=200,
            genericArticleId=300,
        )
        assert m.part_id == 1
        assert m.part_name == "Bolt"
        assert m.part_number == "B-001"
        assert m.quantity == 4
        assert m.article_id == 100
        assert m.article_link_id == 200
        assert m.generic_article_id == 300


# ===================================================================
# AccessoryListRecord
# ===================================================================


class TestAccessoryListRecord:
    def test_full(self) -> None:
        m = AccessoryListRecord(
            accessoryId=10,
            accessoryName="Mounting Kit",
            accessoryNumber="MK-001",
            articleId=5,
            articleLinkId=6,
        )
        assert m.accessory_id == 10
        assert m.accessory_name == "Mounting Kit"
        assert m.accessory_number == "MK-001"
        assert m.article_id == 5
        assert m.article_link_id == 6


# ===================================================================
# TradeNumber
# ===================================================================


class TestTradeNumber:
    def test_full(self) -> None:
        m = TradeNumber(tradeNumber="T-789", mfrName="Hella", mfrId=55)
        assert m.trade_number == "T-789"
        assert m.mfr_name == "Hella"
        assert m.mfr_id == 55


# ===================================================================
# ArticleText
# ===================================================================


class TestArticleText:
    def test_full(self) -> None:
        m = ArticleText(
            textType="description",
            textContent="Premium brake pad",
            lang="en",
        )
        assert m.text_type == "description"
        assert m.text_content == "Premium brake pad"
        assert m.lang == "en"


# ===================================================================
# GenericArticleRef
# ===================================================================


class TestGenericArticleRef:
    def test_full(self) -> None:
        m = GenericArticleRef(
            genericArticleId=5000,
            articleNormName="Oil Filter",
            articleNormNameEnglish="Oil Filter",
            assemblyGroupNodeId=100,
            assemblyGroupName="Filters",
        )
        assert m.generic_article_id == 5000
        assert m.article_norm_name == "Oil Filter"
        assert m.article_norm_name_english == "Oil Filter"
        assert m.assembly_group_node_id == 100
        assert m.assembly_group_name == "Filters"


# ===================================================================
# SearchQueryMatch
# ===================================================================


class TestSearchQueryMatch:
    def test_full(self) -> None:
        m = SearchQueryMatch(matchedBy="articleNumber", matchedTerm="BP-100")
        assert m.matched_by == "articleNumber"
        assert m.matched_term == "BP-100"

    def test_empty(self) -> None:
        m = SearchQueryMatch()
        assert m.matched_by is None
        assert m.matched_term is None


# ===================================================================
# MiscArticleDataRecord
# ===================================================================


class TestMiscArticleDataRecord:
    def test_full(self) -> None:
        m = MiscArticleDataRecord(key="weight", value="1.5kg")
        assert m.key == "weight"
        assert m.value == "1.5kg"


# ===================================================================
# ArticleState
# ===================================================================


class TestArticleState:
    def test_full(self) -> None:
        m = ArticleState(
            articleStateId=1,
            articleStateName="Active",
            articleStateDescription="Currently produced",
        )
        assert m.article_state_id == 1
        assert m.article_state_name == "Active"
        assert m.article_state_description == "Currently produced"


# ===================================================================
# ArticleStatus
# ===================================================================


class TestArticleStatus:
    def test_full(self) -> None:
        m = ArticleStatus(statusId=1, statusName="Normal")
        assert m.status_id == 1
        assert m.status_name == "Normal"


# ===================================================================
# ArticleRecord expanded (Task 2.1)
# ===================================================================


class TestArticleRecordExpanded:
    """Verify the expanded ArticleRecord with nested types."""

    def test_flat_fields(self) -> None:
        data = {
            "articleId": 1,
            "articleNumber": "BP-100",
            "mfrId": 14,
            "mfrName": "Bosch",
            "articleLinkId": 200,
            "genericArticleId": 300,
            "articleNormName": "Brake Pad",
            "articleText": "Premium",
            "hasOEN": True,
            "hasDocuments": False,
            "hasPrices": True,
            "hasUsage": True,
        }
        m = ArticleRecord(**data)
        assert m.article_id == 1
        assert m.mfr_name == "Bosch"
        assert m.has_oe_number is True
        assert m.has_documents is False

    def test_nested_prices(self) -> None:
        data = {
            "articleId": 1,
            "prices": [{"price": 49.99, "currency": "EUR"}],
        }
        m = ArticleRecord(**data)
        assert m.prices is not None
        assert len(m.prices) == 1
        assert m.prices[0].price == 49.99

    def test_nested_documents(self) -> None:
        data = {
            "articleId": 1,
            "documents": [{"documentId": 100, "documentName": "Spec Sheet"}],
        }
        m = ArticleRecord(**data)
        assert m.documents is not None
        assert m.documents[0].document_name == "Spec Sheet"

    def test_nested_images(self) -> None:
        data = {
            "articleId": 1,
            "images": [{"imageId": 5, "imageUrl": "https://example.com/img.jpg"}],
        }
        m = ArticleRecord(**data)
        assert m.images is not None
        assert len(m.images) == 1
        assert m.images[0].image_url == "https://example.com/img.jpg"

    def test_nested_oem_numbers(self) -> None:
        data = {
            "articleId": 1,
            "oemNumbers": [{"oeNumber": "OE-123", "mfrName": "BMW"}],
        }
        m = ArticleRecord(**data)
        assert m.oem_numbers is not None
        assert m.oem_numbers[0].oe_number == "OE-123"

    def test_nested_usage_numbers(self) -> None:
        data = {
            "articleId": 1,
            "usageNumbers": [{"usageNumber": "U-456", "mfrName": "VW"}],
        }
        m = ArticleRecord(**data)
        assert m.usage_numbers is not None
        assert m.usage_numbers[0].usage_number == "U-456"

    def test_nested_replaced_numbers(self) -> None:
        data = {
            "articleId": 1,
            "replacedNumbers": [{"articleId": 99, "articleNumber": "OLD-99"}],
        }
        m = ArticleRecord(**data)
        assert m.replaced_numbers is not None
        assert m.replaced_numbers[0].article_number == "OLD-99"

    def test_nested_replaced_by_numbers(self) -> None:
        data = {
            "articleId": 1,
            "replacedByNumbers": [{"articleId": 200, "articleNumber": "NEW-200"}],
        }
        m = ArticleRecord(**data)
        assert m.replaced_by_numbers is not None
        assert m.replaced_by_numbers[0].article_number == "NEW-200"

    def test_nested_ean_numbers(self) -> None:
        data = {
            "articleId": 1,
            "eanNumbers": [{"eanNumber": "4012345678901"}],
        }
        m = ArticleRecord(**data)
        assert m.ean_numbers is not None
        assert m.ean_numbers[0].ean_number == "4012345678901"

    def test_nested_criteria(self) -> None:
        data = {
            "articleId": 1,
            "articleCriteria": [{"criterionId": 1, "criterionValue": "120"}],
        }
        m = ArticleRecord(**data)
        assert m.criteria is not None
        assert m.criteria[0].criterion_value == "120"

    def test_nested_linkages(self) -> None:
        data = {
            "articleId": 1,
            "linkages": [{"linkageTargetId": 500, "linkingTargetType": "P"}],
        }
        m = ArticleRecord(**data)
        assert m.linkages is not None
        assert m.linkages[0].linking_target_type == "P"

    def test_nested_parts_list(self) -> None:
        data = {
            "articleId": 1,
            "partsList": [{"partId": 10, "partName": "Washer"}],
        }
        m = ArticleRecord(**data)
        assert m.parts_list is not None
        assert m.parts_list[0].part_name == "Washer"

    def test_nested_accessory_list(self) -> None:
        data = {
            "articleId": 1,
            "accessoryList": [{"accessoryId": 5, "accessoryName": "Screw Set"}],
        }
        m = ArticleRecord(**data)
        assert m.accessory_list is not None
        assert m.accessory_list[0].accessory_name == "Screw Set"

    def test_nested_texts(self) -> None:
        data = {
            "articleId": 1,
            "texts": [{"textType": "description", "textContent": "Hello"}],
        }
        m = ArticleRecord(**data)
        assert m.texts is not None
        assert m.texts[0].text_content == "Hello"

    def test_nested_trade_numbers(self) -> None:
        data = {
            "articleId": 1,
            "tradeNumbers": [{"tradeNumber": "T-001", "mfrName": "Hella"}],
        }
        m = ArticleRecord(**data)
        assert m.trade_numbers is not None
        assert m.trade_numbers[0].trade_number == "T-001"

    def test_nested_generic_articles(self) -> None:
        data = {
            "articleId": 1,
            "genericArticles": [{"genericArticleId": 5000, "articleNormName": "Filter"}],
        }
        m = ArticleRecord(**data)
        assert m.generic_articles is not None
        assert m.generic_articles[0].article_norm_name == "Filter"

    def test_nested_accessories(self) -> None:
        data = {
            "articleId": 1,
            "accessories": [{"articleId": 99, "articleNumber": "ACC-99"}],
        }
        m = ArticleRecord(**data)
        assert m.accessories is not None
        assert m.accessories[0].article_number == "ACC-99"

    def test_search_query_match(self) -> None:
        data = {
            "articleId": 1,
            "searchQueryMatch": {"matchedBy": "articleNumber", "matchedTerm": "BP"},
        }
        m = ArticleRecord(**data)
        assert m.search_query_match is not None
        assert m.search_query_match.matched_by == "articleNumber"

    def test_misc_data(self) -> None:
        data = {
            "articleId": 1,
            "miscData": [{"key": "color", "value": "red"}],
        }
        m = ArticleRecord(**data)
        assert m.misc_data is not None
        assert m.misc_data[0].key == "color"

    def test_article_state(self) -> None:
        data = {
            "articleId": 1,
            "articleState": {"articleStateId": 1, "articleStateName": "Active"},
        }
        m = ArticleRecord(**data)
        assert m.article_state is not None
        assert m.article_state.article_state_name == "Active"

    def test_article_status(self) -> None:
        data = {
            "articleId": 1,
            "articleStatus": {"statusId": 1, "statusName": "Normal"},
        }
        m = ArticleRecord(**data)
        assert m.article_status is not None
        assert m.article_status.status_name == "Normal"

    def test_extra_allowed(self) -> None:
        data = {"articleId": 1, "unknownField": "present"}
        m = ArticleRecord(**data)
        assert m.model_extra is not None
        assert m.model_extra.get("unknownField") == "present"

    def test_serialization_round_trip(self) -> None:
        original = ArticleRecord(
            article_id=1,
            article_number="X",
            mfr_name="Bosch",
            prices=[ArticlePrice(price=10.0)],
        )
        dumped = original.model_dump(by_alias=True, exclude_none=True)
        restored = ArticleRecord(**dumped)
        assert restored.article_id == 1
        assert restored.prices is not None
        assert restored.prices[0].price == 10.0


# ===================================================================
# ArticleSearchResult (Task 2.2)
# ===================================================================


class TestArticleSearchResult:
    def test_with_articles_and_metadata(self) -> None:
        sr = ArticleSearchResult(
            articles=[ArticleRecord(articleId=1)],
            totalMatchingArticles=100,
            maxAllowedPage=10,
        )
        assert sr.total_matching_articles == 100
        assert sr.max_allowed_page == 10
        assert len(sr.articles) == 1

    def test_defaults(self) -> None:
        sr = ArticleSearchResult()
        assert sr.articles == []
        assert sr.total_matching_articles is None
        assert sr.max_allowed_page is None

    def test_from_camel_case(self) -> None:
        sr = ArticleSearchResult(totalMatchingArticles=42, maxAllowedPage=5)
        assert sr.total_matching_articles == 42
        assert sr.max_allowed_page == 5


# ===================================================================
# ArticleSummary — unchanged from Phase 1
# ===================================================================


class TestArticleSummary:
    def test_still_works(self) -> None:
        m = ArticleSummary(articleId=1, articleNumber="X", brandName="B", brandNo=2)
        assert m.article_id == 1
        assert m.article_number == "X"
        assert m.brand_name == "B"
        assert m.brand_no == 2
