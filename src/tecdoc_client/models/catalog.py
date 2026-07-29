"""Pydantic v2 models for TecdocToCat catalog navigation.

These are MVP stubs — full field coverage comes in Phase 2.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class AssemblyGroupNode(BaseModel):
    """Node in the assembly group tree hierarchy."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    assembly_group_node_id: int | None = Field(None, alias="assemblyGroupNodeId")
    assembly_group_name: str | None = Field(None, alias="assemblyGroupName")
    parent_node_id: int | None = Field(None, alias="parentNodeId")
    has_childs: bool | None = Field(None, alias="hasChilds")
    has_articles: bool | None = Field(None, alias="hasArticles")
    sort_number: int | None = Field(None, alias="sortNumber")
    linkage_target_type: str | None = Field(None, alias="linkageTargetType")


class ShortCut(BaseModel):
    """Catalog shortcut (quick navigation link)."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    short_cut_id: int | None = Field(None, alias="shortCutId")
    short_cut_name: str | None = Field(None, alias="shortCutName")
    quick_view: str | None = Field(None, alias="quickView")


class GenericArticle(BaseModel):
    """Generic article reference within the catalog tree."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    generic_article_id: int | None = Field(None, alias="genericArticleId")
    article_norm_name: str | None = Field(None, alias="articleNormName")
    article_norm_name_english: str | None = Field(None, alias="articleNormNameEnglish")
    assembly_group_node_id: int | None = Field(None, alias="assemblyGroupNodeId")
    assembly_group_name: str | None = Field(None, alias="assemblyGroupName")
    brand_no: int | None = Field(None, alias="brandNo")
    brand_name: str | None = Field(None, alias="brandName")
    data_supplier_id: int | None = Field(None, alias="dataSupplierId")
