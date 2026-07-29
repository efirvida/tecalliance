"""Pydantic v2 models for TecdocToCat article data.

These are MVP stubs — full field coverage comes in Phase 2.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class ArticleSummary(BaseModel):
    """Lightweight article search result from ``getArticleDirectSearchAllNumbersWithState``."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    article_id: int | None = Field(None, alias="articleId")
    article_number: str | None = Field(None, alias="articleNumber")
    brand_name: str | None = Field(None, alias="brandName")
    brand_no: int | None = Field(None, alias="brandNo")
    generic_article_id: int | None = Field(None, alias="genericArticleId")
    article_link_id: int | None = Field(None, alias="articleLinkId")


class ArticleRecord(BaseModel):
    """Full article detail record — stub for Phase 2 expansion."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    article_id: int | None = Field(None, alias="articleId")
    article_number: str | None = Field(None, alias="articleNumber")
    mfr_id: int | None = Field(None, alias="mfrId")
    mfr_name: str | None = Field(None, alias="mfrName")
    article_link_id: int | None = Field(None, alias="articleLinkId")
    generic_article_id: int | None = Field(None, alias="genericArticleId")
    article_norm_name: str | None = Field(None, alias="articleNormName")
    article_norm_name_english: str | None = Field(None, alias="articleNormNameEnglish")
    article_text: str | None = Field(None, alias="articleText")
    has_oe_number: bool | None = Field(None, alias="hasOEN")
    has_documents: bool | None = Field(None, alias="hasDocuments")
    has_prices: bool | None = Field(None, alias="hasPrices")
    has_usage_number: bool | None = Field(None, alias="hasUsage")


class ArticlePrice(BaseModel):
    """Article price information — stub for Phase 2 expansion."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    price: float | None = Field(None, alias="price")
    currency: str | None = Field(None, alias="currency")
    price_type: str | None = Field(None, alias="priceType")
    valid_from: str | None = Field(None, alias="validFrom")
