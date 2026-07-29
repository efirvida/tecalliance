"""Pydantic v2 models for TecdocToCat reference data."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class Manufacturer(BaseModel):
    """Manufacturer entity (e.g. BMW, Audi, Bosch)."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    manu_id: int | None = Field(None, alias="manuId")
    manu_name: str | None = Field(None, alias="manuName")
    manu_name_english: str | None = Field(None, alias="manuNameEnglish")
    logo_doc_id: int | None = Field(None, alias="logoDocId")
    logo_doc_id2: int | None = Field(None, alias="logoDocId2")
    logo_doc_id3: int | None = Field(None, alias="logoDocId3")
    logo_doc_id4: int | None = Field(None, alias="logoDocId4")


class ModelSeries(BaseModel):
    """Vehicle model series (e.g. 3 Series, Golf)."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    model_id: int | None = Field(None, alias="modelId")
    model_name: str | None = Field(None, alias="modelName")
    model_name_english: str | None = Field(None, alias="modelNameEnglish")
    year_of_construction_from: int | None = Field(None, alias="yearOfConstructionFrom")
    year_of_construction_to: int | None = Field(None, alias="yearOfConstructionTo")


class Brand(BaseModel):
    """Brand entity used for categorization."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    brand_id: int | None = Field(None, alias="brandId")
    brand_name: str | None = Field(None, alias="brandName")
    brand_name_english: str | None = Field(None, alias="brandNameEnglish")
    logo_doc_id: int | None = Field(None, alias="logoDocId")


class Language(BaseModel):
    """Language code and description."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    lang_code: str | None = Field(None, alias="langCode")
    lang_description: str | None = Field(None, alias="langDescription")


class Country(BaseModel):
    """Country code and description."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    country_code: str | None = Field(None, alias="countryCode")
    country_description: str | None = Field(None, alias="countryDescription")
    country_code_iso2: str | None = Field(None, alias="countryCodeIso2")


class Version(BaseModel):
    """API version information."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    version: str | None = Field(None, alias="version")
    build_date: str | None = Field(None, alias="buildDate")
    build_number: int | None = Field(None, alias="buildNumber")
