"""Pydantic v2 models for TecdocToCat catalog navigation."""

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


class ShortCutGroup(BaseModel):
    """Catalog shortcut group with nested assembly group nodes.

    Richer than :class:`ShortCut` — includes the full assembly group
    node list under each shortcut.
    """

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    short_cut_id: int | None = Field(None, alias="shortCutId")
    short_cut_name: str | None = Field(None, alias="shortCutName")
    quick_view: str | None = Field(None, alias="quickView")
    assembly_group_nodes: list[AssemblyGroupNode] | None = Field(
        None,
        alias="assemblyGroupNodes",
    )


class CriteriaRecord(BaseModel):
    """Criterion / filter record from catalog criteria search.

    Used by ``getCriteria2`` to describe available filters for an
    assembly group node — e.g. dimensions, technical attributes,
    mandatory vs optional.
    """

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    criteria_id: int | None = Field(None, alias="criteriaId")
    criteria_description: str | None = Field(None, alias="criteriaDescription")
    criteria_type: str | None = Field(None, alias="criteriaType")
    raw_value: str | None = Field(None, alias="rawValue")
    formatted_value: str | None = Field(None, alias="formattedValue")
    is_mandatory: bool | None = Field(None, alias="isMandatory")
    is_interval: bool | None = Field(None, alias="isInterval")
    unit: str | None = Field(None, alias="unit")
    successor_criteria_id: int | None = Field(None, alias="successorCriteriaId")
    display_type: str | None = Field(None, alias="displayType")


class KeyValuePair(BaseModel):
    """Generic key-value pair with optional description.

    Used by ``getKeyValues`` for criteria value lookups.
    """

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    key: str | None = Field(None, alias="key")
    value: str | None = Field(None, alias="value")
    description: str | None = Field(None, alias="description")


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
