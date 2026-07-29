"""Pydantic v2 models for the TecdocToCat Pegasus 3.0 JSON API."""

from tecdoc_client.models.article import ArticlePrice, ArticleRecord, ArticleSummary
from tecdoc_client.models.catalog import AssemblyGroupNode, GenericArticle, ShortCut
from tecdoc_client.models.reference import (
    Brand,
    Country,
    Language,
    Manufacturer,
    ModelSeries,
    Version,
)
from tecdoc_client.models.vehicle import (
    LinkageTargetDetails,
    LinkageTargetResult,
    VehicleSearchCriteria,
)

__all__ = [
    "ArticlePrice",
    "ArticleRecord",
    "ArticleSummary",
    "AssemblyGroupNode",
    "Brand",
    "Country",
    "GenericArticle",
    "Language",
    "LinkageTargetDetails",
    "LinkageTargetResult",
    "Manufacturer",
    "ModelSeries",
    "ShortCut",
    "VehicleSearchCriteria",
    "Version",
]
