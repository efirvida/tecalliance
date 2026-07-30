"""Pydantic v2 models for TecdocToCat article data.

Full ArticleRecord with 15+ nested model types matching Pegasus 3.0 XSD.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

# ---------------------------------------------------------------------------
# Lightweight search result (Phase 1 — unchanged)
# ---------------------------------------------------------------------------


class ArticleSummary(BaseModel):
    """Lightweight article search result from ``getArticleDirectSearchAllNumbersWithState``."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    article_id: int | None = Field(None, alias="articleId")
    article_number: str | None = Field(None, alias="articleNumber")
    brand_name: str | None = Field(None, alias="brandName")
    brand_no: int | None = Field(None, alias="brandNo")
    generic_article_id: int | None = Field(None, alias="genericArticleId")
    article_link_id: int | None = Field(None, alias="articleLinkId")


# ---------------------------------------------------------------------------
# Nested detail models — one per nested array in ArticleRecord
# ---------------------------------------------------------------------------


class ArticlePrice(BaseModel):
    """Article price information."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    price: float | None = Field(None, alias="price")
    currency: str | None = Field(None, alias="currency")
    price_type: str | None = Field(None, alias="priceType")
    valid_from: str | None = Field(None, alias="validFrom")
    quantity: int | None = Field(None, alias="quantity")
    amount: str | None = Field(None, alias="amount")
    unit: str | None = Field(None, alias="unit")


class ArticleDocument(BaseModel):
    """Link to an article-related document (PDF, image, etc.)."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    document_id: int | None = Field(None, alias="documentId")
    document_type: str | None = Field(None, alias="documentType")
    document_name: str | None = Field(None, alias="documentName")
    document_url: str | None = Field(None, alias="documentUrl")


class ArticleImage(BaseModel):
    """Article image reference."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    image_id: int | None = Field(None, alias="imageId")
    image_name: str | None = Field(None, alias="imageName")
    image_url: str | None = Field(None, alias="imageUrl")
    image_type: str | None = Field(None, alias="imageType")
    thumbnail_url: str | None = Field(None, alias="thumbnailUrl")


class OENumber(BaseModel):
    """Original Equipment (OE) cross-reference number."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    oe_number: str | None = Field(None, alias="oeNumber")
    mfr_name: str | None = Field(None, alias="mfrName")
    mfr_id: int | None = Field(None, alias="mfrId")
    article_link_id: int | None = Field(None, alias="articleLinkId")


class UsageNumber(BaseModel):
    """Vehicle-specific usage number for an article."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    usage_number: str | None = Field(None, alias="usageNumber")
    mfr_name: str | None = Field(None, alias="mfrName")
    mfr_id: int | None = Field(None, alias="mfrId")


class ArticleRef(BaseModel):
    """Reusable reference to another article (replaced / replaced-by / accessory)."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    article_id: int | None = Field(None, alias="articleId")
    article_number: str | None = Field(None, alias="articleNumber")
    mfr_name: str | None = Field(None, alias="mfrName")
    mfr_id: int | None = Field(None, alias="mfrId")
    article_link_id: int | None = Field(None, alias="articleLinkId")


class EANumber(BaseModel):
    """European Article Number (EAN) / GTIN for an article."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    ean_number: str | None = Field(None, alias="eanNumber")
    article_link_id: int | None = Field(None, alias="articleLinkId")


class ArticleCriteria(BaseModel):
    """Article criterion (attribute) — e.g. dimensions, technical data."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    criterion_id: int | None = Field(None, alias="criterionId")
    criterion_description: str | None = Field(None, alias="criterionDescription")
    criterion_unit: str | None = Field(None, alias="criterionUnit")
    criterion_value: str | None = Field(None, alias="criterionValue")
    criterion_short_code: str | None = Field(None, alias="criterionShortCode")
    criterion_type: str | None = Field(None, alias="criterionType")


class ArticleLinkage(BaseModel):
    """Link from an article to a vehicle / engine / axle / etc."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    linkage_target_id: int | None = Field(None, alias="linkageTargetId")
    linkage_target_type: str | None = Field(None, alias="linkageTargetType")
    article_link_id: int | None = Field(None, alias="articleLinkId")
    linking_target_id: int | None = Field(None, alias="linkingTargetId")
    linking_target_type: str | None = Field(None, alias="linkingTargetType")


class PartsListRecord(BaseModel):
    """Single entry in an article's assembly part list."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    part_id: int | None = Field(None, alias="partId")
    part_name: str | None = Field(None, alias="partName")
    part_number: str | None = Field(None, alias="partNumber")
    quantity: int | None = Field(None, alias="quantity")
    article_id: int | None = Field(None, alias="articleId")
    article_link_id: int | None = Field(None, alias="articleLinkId")
    generic_article_id: int | None = Field(None, alias="genericArticleId")


class AccessoryListRecord(BaseModel):
    """Single accessory entry for an article."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    accessory_id: int | None = Field(None, alias="accessoryId")
    accessory_name: str | None = Field(None, alias="accessoryName")
    accessory_number: str | None = Field(None, alias="accessoryNumber")
    article_id: int | None = Field(None, alias="articleId")
    article_link_id: int | None = Field(None, alias="articleLinkId")


class TradeNumber(BaseModel):
    """Alternative trade / supplier number for an article."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    trade_number: str | None = Field(None, alias="tradeNumber")
    mfr_name: str | None = Field(None, alias="mfrName")
    mfr_id: int | None = Field(None, alias="mfrId")


class ArticleText(BaseModel):
    """Localized text block attached to an article."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    text_type: str | None = Field(None, alias="textType")
    text_content: str | None = Field(None, alias="textContent")
    lang: str | None = Field(None, alias="lang")


class ArticleLinkageDetail(BaseModel):
    """Detailed linkage information between an article and its linking target.

    Extends the minimal :class:`ArticleLinkage` with descriptive fields
    returned by ``getArticleLinkedAllLinkingTargetManufacturer``.
    """

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    article_link_id: int | None = Field(None, alias="articleLinkId")
    linking_target_id: int | None = Field(None, alias="linkingTargetId")
    linking_target_type: str | None = Field(None, alias="linkingTargetType")
    linkage_description: str | None = Field(None, alias="linkageDescription")
    mfr_id: int | None = Field(None, alias="mfrId")
    mfr_name: str | None = Field(None, alias="mfrName")
    brand_no: int | None = Field(None, alias="brandNo")
    brand_name: str | None = Field(None, alias="brandName")
    generic_article_id: int | None = Field(None, alias="genericArticleId")
    article_norm_name: str | None = Field(None, alias="articleNormName")


class ArticleManufacturerLink(BaseModel):
    """Mapping between an article and linked manufacturers.

    Returned by ``getArticleLinkedAllLinkingTargetManufacturer``.
    """

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    article_link_id: int | None = Field(None, alias="articleLinkId")
    linked_manufacturer_id: int | None = Field(None, alias="linkedManufacturerId")
    linked_manufacturer_name: str | None = Field(
        None,
        alias="linkedManufacturerName",
    )
    linking_target_type: str | None = Field(None, alias="linkingTargetType")


class GenericArticleRef(BaseModel):
    """Reference to a generic article type."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    generic_article_id: int | None = Field(None, alias="genericArticleId")
    article_norm_name: str | None = Field(None, alias="articleNormName")
    article_norm_name_english: str | None = Field(None, alias="articleNormNameEnglish")
    assembly_group_node_id: int | None = Field(None, alias="assemblyGroupNodeId")
    assembly_group_name: str | None = Field(None, alias="assemblyGroupName")


class SearchQueryMatch(BaseModel):
    """How an article result matched the original search query."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    matched_by: str | None = Field(None, alias="matchedBy")
    matched_term: str | None = Field(None, alias="matchedTerm")


class MiscArticleDataRecord(BaseModel):
    """Key-value pair for miscellaneous article metadata."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    key: str | None = Field(None, alias="key")
    value: str | None = Field(None, alias="value")


class ArticleState(BaseModel):
    """Article state information (availability, lifecycle, etc.)."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    article_state_id: int | None = Field(None, alias="articleStateId")
    article_state_name: str | None = Field(None, alias="articleStateName")
    article_state_description: str | None = Field(None, alias="articleStateDescription")


class ArticleStatus(BaseModel):
    """Status / flag metadata for an article."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    status_id: int | None = Field(None, alias="statusId")
    status_name: str | None = Field(None, alias="statusName")


# ---------------------------------------------------------------------------
# Core article record — main data model
# ---------------------------------------------------------------------------


class ArticleRecord(BaseModel):
    """Full article detail record with all nested data types.

    Field presence depends on which ``include_*`` flags were passed
    to the search operation.  All nested fields are ``Optional`` and
    ``extra="allow"`` tolerates future API additions.
    """

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    # -- Core identifiers ---------------------------------------------------
    article_id: int | None = Field(None, alias="articleId")
    article_number: str | None = Field(None, alias="articleNumber")
    mfr_id: int | None = Field(None, alias="mfrId")
    mfr_name: str | None = Field(None, alias="mfrName")
    article_link_id: int | None = Field(None, alias="articleLinkId")
    generic_article_id: int | None = Field(None, alias="genericArticleId")

    # -- Naming -------------------------------------------------------------
    article_norm_name: str | None = Field(None, alias="articleNormName")
    article_norm_name_english: str | None = Field(None, alias="articleNormNameEnglish")
    article_text: str | None = Field(None, alias="articleText")

    # -- Has-flags ----------------------------------------------------------
    has_oe_number: bool | None = Field(None, alias="hasOEN")
    has_documents: bool | None = Field(None, alias="hasDocuments")
    has_prices: bool | None = Field(None, alias="hasPrices")
    has_usage_number: bool | None = Field(None, alias="hasUsage")

    # -- State & status -----------------------------------------------------
    article_state: ArticleState | None = Field(None, alias="articleState")
    article_status: ArticleStatus | None = Field(None, alias="articleStatus")

    # -- Nested detail arrays (all Optional — present only when requested) --
    generic_articles: list[GenericArticleRef] | None = Field(None, alias="genericArticles")
    oem_numbers: list[OENumber] | None = Field(None, alias="oemNumbers")
    prices: list[ArticlePrice] | None = Field(None, alias="prices")
    documents: list[ArticleDocument] | None = Field(None, alias="documents")
    images: list[ArticleImage] | None = Field(None, alias="images")
    texts: list[ArticleText] | None = Field(None, alias="texts")
    usage_numbers: list[UsageNumber] | None = Field(None, alias="usageNumbers")
    replaced_numbers: list[ArticleRef] | None = Field(None, alias="replacedNumbers")
    replaced_by_numbers: list[ArticleRef] | None = Field(None, alias="replacedByNumbers")
    ean_numbers: list[EANumber] | None = Field(None, alias="eanNumbers")
    criteria: list[ArticleCriteria] | None = Field(None, alias="articleCriteria")
    linkages: list[ArticleLinkage] | None = Field(None, alias="linkages")
    parts_list: list[PartsListRecord] | None = Field(None, alias="partsList")
    accessory_list: list[AccessoryListRecord] | None = Field(None, alias="accessoryList")
    trade_numbers: list[TradeNumber] | None = Field(None, alias="tradeNumbers")
    main_articles: list[GenericArticleRef] | None = Field(None, alias="mainArticles")
    accessories: list[ArticleRef] | None = Field(None, alias="accessories")
    search_query_match: SearchQueryMatch | None = Field(None, alias="searchQueryMatch")
    misc_data: list[MiscArticleDataRecord] | None = Field(None, alias="miscData")


# ---------------------------------------------------------------------------
# Search result wrapper — returned by get_articles
# ---------------------------------------------------------------------------


class ArticleSearchResult(BaseModel):
    """Wraps a list of articles with pagination metadata.

    Attributes:
        articles: The list of article records.
        total_matching_articles: Total matching count (if returned by API).
        max_allowed_page: Maximum page allowed by API pagination.
    """

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    articles: list[ArticleRecord] = Field(default_factory=list)
    total_matching_articles: int | None = Field(None, alias="totalMatchingArticles")
    max_allowed_page: int | None = Field(None, alias="maxAllowedPage")
