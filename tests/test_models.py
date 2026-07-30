"""Model validation tests — Pydantic deserialization, alias mapping, and serialization."""

from __future__ import annotations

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
from tecdoc_client.models.vehicle import LinkageTargetDetails, VehicleSearchCriteria

# ---------------------------------------------------------------------------
# Article models
# ---------------------------------------------------------------------------


class TestArticleSummary:
    """Tests for ArticleSummary deserialization from camelCase JSON."""

    def test_from_camel_case_json(self) -> None:
        data = {
            "articleId": 12345,
            "articleNumber": "ABC-123",
            "brandName": "Bosch",
            "brandNo": 42,
            "genericArticleId": 999,
            "articleLinkId": 555,
        }
        model = ArticleSummary(**data)
        assert model.article_id == 12345
        assert model.article_number == "ABC-123"
        assert model.brand_name == "Bosch"
        assert model.brand_no == 42
        assert model.generic_article_id == 999
        assert model.article_link_id == 555

    def test_optional_fields_default_to_none(self) -> None:
        model = ArticleSummary(articleNumber="TEST")
        assert model.article_number == "TEST"
        assert model.article_id is None
        assert model.brand_name is None
        assert model.brand_no is None
        assert model.generic_article_id is None
        assert model.article_link_id is None

    def test_preserves_unknown_fields(self) -> None:
        data = {"articleId": 1, "articleNumber": "X", "futureField": "present"}
        model = ArticleSummary(**data)
        assert model.article_id == 1
        # Pydantic v2 with extra="allow" stores unknown fields in model_extra
        assert model.model_extra is not None
        assert model.model_extra.get("futureField") == "present"

    def test_serialization_round_trip(self) -> None:
        original = ArticleSummary(
            article_id=1,
            article_number="X",
            brand_name="B",
            brand_no=2,
        )
        dumped = original.model_dump(by_alias=True, exclude_none=True)
        restored = ArticleSummary(**dumped)
        assert restored.article_id == 1
        assert restored.article_number == "X"
        assert restored.brand_name == "B"
        assert restored.brand_no == 2

    def test_exclude_none_leaves_only_set_fields(self) -> None:
        model = ArticleSummary(article_id=1, article_number="X")
        dumped = model.model_dump(by_alias=True, exclude_none=True)
        assert dumped == {"articleId": 1, "articleNumber": "X"}


class TestArticleRecord:
    """Tests for ArticleRecord deserialization."""

    def test_from_camel_case_json(self) -> None:
        data = {
            "articleId": 100,
            "articleNumber": "ART-100",
            "mfrId": 14,
            "mfrName": "BMW",
            "articleLinkId": 200,
            "genericArticleId": 300,
            "articleNormName": "Brake Pad",
            "articleNormNameEnglish": "Brake Pad",
            "articleText": "Premium brake pad for 3 Series",
            "hasOEN": True,
            "hasDocuments": False,
            "hasPrices": True,
            "hasUsage": True,
        }
        model = ArticleRecord(**data)
        assert model.article_id == 100
        assert model.article_number == "ART-100"
        assert model.mfr_id == 14
        assert model.mfr_name == "BMW"
        assert model.article_link_id == 200
        assert model.generic_article_id == 300
        assert model.article_norm_name == "Brake Pad"
        assert model.article_text == "Premium brake pad for 3 Series"
        assert model.has_oe_number is True
        assert model.has_documents is False
        assert model.has_prices is True
        assert model.has_usage_number is True

    def test_preserves_unknown_fields(self) -> None:
        data = {"articleId": 1, "articleNumber": "X", "extraField": 42}
        model = ArticleRecord(**data)
        assert model.article_id == 1
        assert model.model_extra is not None
        assert model.model_extra.get("extraField") == 42


class TestArticlePrice:
    """Tests for ArticlePrice deserialization."""

    def test_from_camel_case_json(self) -> None:
        data = {
            "price": 49.99,
            "currency": "EUR",
            "priceType": "retail",
            "validFrom": "2025-01-01",
        }
        model = ArticlePrice(**data)
        assert model.price == 49.99
        assert model.currency == "EUR"
        assert model.price_type == "retail"
        assert model.valid_from == "2025-01-01"

    def test_optional_fields_none(self) -> None:
        model = ArticlePrice(price=10.0)
        assert model.price == 10.0
        assert model.currency is None
        assert model.price_type is None
        assert model.valid_from is None


# ---------------------------------------------------------------------------
# Catalog models
# ---------------------------------------------------------------------------


class TestAssemblyGroupNode:
    """Tests for AssemblyGroupNode deserialization."""

    def test_from_camel_case_json(self) -> None:
        data = {
            "assemblyGroupNodeId": 1001,
            "assemblyGroupName": "Brake System",
            "parentNodeId": 500,
            "hasChilds": True,
            "hasArticles": True,
            "sortNumber": 1,
            "linkageTargetType": "P",
        }
        model = AssemblyGroupNode(**data)
        assert model.assembly_group_node_id == 1001
        assert model.assembly_group_name == "Brake System"
        assert model.parent_node_id == 500
        assert model.has_childs is True
        assert model.has_articles is True
        assert model.sort_number == 1
        assert model.linkage_target_type == "P"

    def test_leaf_node(self) -> None:
        data = {
            "assemblyGroupNodeId": 1002,
            "assemblyGroupName": "Brake Pads",
            "parentNodeId": 1001,
            "hasChilds": False,
            "hasArticles": True,
        }
        model = AssemblyGroupNode(**data)
        assert model.has_childs is False
        assert model.has_articles is True

    def test_preserves_unknown_fields(self) -> None:
        data = {"assemblyGroupNodeId": 1, "assemblyGroupName": "X", "future": "yes"}
        model = AssemblyGroupNode(**data)
        assert model.assembly_group_node_id == 1
        assert model.model_extra is not None
        assert model.model_extra.get("future") == "yes"


class TestShortCut:
    """Tests for ShortCut deserialization."""

    def test_from_camel_case_json(self) -> None:
        data = {
            "shortCutId": 10,
            "shortCutName": "Brakes",
            "quickView": "default",
        }
        model = ShortCut(**data)
        assert model.short_cut_id == 10
        assert model.short_cut_name == "Brakes"
        assert model.quick_view == "default"

    def test_optional_fields_none(self) -> None:
        model = ShortCut(shortCutId=1)
        assert model.short_cut_id == 1
        assert model.short_cut_name is None
        assert model.quick_view is None


class TestGenericArticle:
    """Tests for GenericArticle deserialization."""

    def test_from_camel_case_json(self) -> None:
        data = {
            "genericArticleId": 5000,
            "articleNormName": "Oil Filter",
            "articleNormNameEnglish": "Oil Filter",
            "assemblyGroupNodeId": 100,
            "assemblyGroupName": "Filters",
            "brandNo": 42,
            "brandName": "Bosch",
            "dataSupplierId": 1,
        }
        model = GenericArticle(**data)
        assert model.generic_article_id == 5000
        assert model.article_norm_name == "Oil Filter"
        assert model.article_norm_name_english == "Oil Filter"
        assert model.assembly_group_node_id == 100
        assert model.assembly_group_name == "Filters"
        assert model.brand_no == 42
        assert model.brand_name == "Bosch"
        assert model.data_supplier_id == 1


# ---------------------------------------------------------------------------
# Reference models
# ---------------------------------------------------------------------------


class TestManufacturer:
    def test_camel_case_to_snake_case(self) -> None:
        data = {"manuId": 14, "manuName": "BMW"}
        model = Manufacturer(**data)
        assert model.manu_id == 14
        assert model.manu_name == "BMW"

    def test_exclude_none_round_trip(self) -> None:
        model = Manufacturer(manu_id=14, manu_name="BMW")
        dumped = model.model_dump(by_alias=True, exclude_none=True)
        assert dumped == {"manuId": 14, "manuName": "BMW"}

    def test_preserves_unknown(self) -> None:
        data = {"manuId": 1, "manuName": "X", "extra": 42}
        model = Manufacturer(**data)
        assert model.manu_id == 1
        assert model.model_extra is not None
        assert model.model_extra.get("extra") == 42


class TestModelSeries:
    def test_from_camel_case_json(self) -> None:
        data = {
            "modelId": 623,
            "modelName": "3 Series",
            "yearOfConstructionFrom": 2018,
            "yearOfConstructionTo": 2024,
        }
        model = ModelSeries(**data)
        assert model.model_id == 623
        assert model.model_name == "3 Series"
        assert model.year_of_construction_from == 2018
        assert model.year_of_construction_to == 2024


class TestBrand:
    def test_from_camel_case_json(self) -> None:
        data = {"brandId": 1, "brandName": "BMW"}
        model = Brand(**data)
        assert model.brand_id == 1
        assert model.brand_name == "BMW"


class TestLanguage:
    def test_from_camel_case_json(self) -> None:
        data = {"langCode": "en", "langDescription": "English"}
        model = Language(**data)
        assert model.lang_code == "en"
        assert model.lang_description == "English"


class TestCountry:
    def test_from_camel_case_json(self) -> None:
        data = {
            "countryCode": "DE",
            "countryDescription": "Germany",
            "countryCodeIso2": "DE",
        }
        model = Country(**data)
        assert model.country_code == "DE"
        assert model.country_description == "Germany"
        assert model.country_code_iso2 == "DE"

    def test_optional_fields_none(self) -> None:
        model = Country(countryCode="XX")
        assert model.country_code == "XX"
        assert model.country_description is None
        assert model.country_code_iso2 is None


class TestVersion:
    def test_from_camel_case_json(self) -> None:
        data = {"version": "2025.07", "buildDate": "2025-07-29", "buildNumber": 12345}
        model = Version(**data)
        assert model.version == "2025.07"
        assert model.build_date == "2025-07-29"
        assert model.build_number == 12345


# ---------------------------------------------------------------------------
# Vehicle models
# ---------------------------------------------------------------------------


class TestLinkageTargetDetails:
    def test_full_vehicle_details(self) -> None:
        data = {
            "carId": 123,
            "manuId": 14,
            "manuName": "BMW",
            "modelId": 623,
            "modelName": "3 Series",
            "linkageTargetType": "P",
            "powerHp": 200,
            "fuelTypeName": "Diesel",
            "cylinderCapacity": 2000,
            "yearOfConstructionFrom": 2018,
            "yearOfConstructionTo": 2024,
            "tonnage": 1.9,
            "seatingCapacity": 5,
            "kbaNumber": "0005ABC",
            "motorType": "B47D20",
            "bodyType": "Limousine",
            "transmissionType": "Automatic",
        }
        model = LinkageTargetDetails(**data)
        assert model.car_id == 123
        assert model.manu_name == "BMW"
        assert model.power_hp == 200
        assert model.fuel_type_name == "Diesel"
        assert model.cylinder_capacity == 2000
        assert model.tonnage == 1.9
        assert model.kba_number == "0005ABC"
        assert model.motor_type == "B47D20"

    def test_missing_fields_are_none(self) -> None:
        model = LinkageTargetDetails(carId=1, manuName="Test")
        assert model.car_id == 1
        assert model.manu_name == "Test"
        assert model.manu_id is None
        assert model.model_id is None
        assert model.power_hp is None
        assert model.fuel_type_name is None

    def test_preserves_unknown_fields(self) -> None:
        data = {"carId": 1, "manuName": "X", "newApiField": "value"}
        model = LinkageTargetDetails(**data)
        assert model.car_id == 1
        assert model.model_extra is not None
        assert model.model_extra.get("newApiField") == "value"

    def test_serialization_round_trip(self) -> None:
        data = {
            "carId": 100,
            "manuId": 14,
            "manuName": "BMW",
            "linkageTargetType": "P",
            "powerHp": 200,
        }
        model = LinkageTargetDetails(**data)
        dumped = model.model_dump(by_alias=True, exclude_none=True)
        restored = LinkageTargetDetails(**dumped)
        assert restored.car_id == 100
        assert restored.manu_id == 14
        assert restored.power_hp == 200

    def test_bool_fields(self) -> None:
        data = {
            "carId": 1,
            "manuName": "X",
            "hasAxle": True,
            "hasMotor": False,
            "hasBrake": True,
        }
        model = LinkageTargetDetails(**data)
        assert model.has_axle is True
        assert model.has_motor is False
        assert model.has_brake is True


class TestVehicleSearchCriteria:
    def test_from_camel_case_json(self) -> None:
        data = {
            "carId": 100,
            "manuId": 14,
            "modelId": 623,
            "modelDescription": "3 Series",
            "yearOfConstruction": 2020,
            "powerHpFrom": 150,
            "powerHpTo": 200,
        }
        model = VehicleSearchCriteria(**data)
        assert model.car_id == 100
        assert model.manu_id == 14
        assert model.model_id == 623
        assert model.model_description == "3 Series"
        assert model.year_of_construction == 2020
        assert model.power_hp_from == 150
        assert model.power_hp_to == 200
