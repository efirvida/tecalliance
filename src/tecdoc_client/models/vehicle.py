"""Pydantic v2 models for TecdocToCat vehicle data."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class LinkageTargetDetails(BaseModel):
    """Full vehicle/linkage-target details (40+ fields covering all target types).

    Field presence varies by ``linkageTargetType`` — all fields are
    ``Optional`` with ``extra="allow"`` to tolerate API additions.
    """

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    # -- Core identifiers ---------------------------------------------------
    car_id: int | None = Field(None, alias="carId")
    manu_id: int | None = Field(None, alias="manuId")
    manu_name: str | None = Field(None, alias="manuName")
    model_id: int | None = Field(None, alias="modelId")
    model_name: str | None = Field(None, alias="modelName")
    model_name_english: str | None = Field(None, alias="modelNameEnglish")

    # -- Vehicle type -------------------------------------------------------
    linkage_target_type: str | None = Field(None, alias="linkageTargetType")
    car_type: str | None = Field(None, alias="carType")

    # -- Identification -----------------------------------------------------
    kba_number: str | None = Field(None, alias="kbaNumber")
    abe_number: str | None = Field(None, alias="abeNumber")
    type_number: str | None = Field(None, alias="typeNumber")
    type_number_english: str | None = Field(None, alias="typeNumberEnglish")
    has_axle: bool | None = Field(None, alias="hasAxle")
    has_motor: bool | None = Field(None, alias="hasMotor")
    has_brake: bool | None = Field(None, alias="hasBrake")

    # -- Years --------------------------------------------------------------
    year_of_construction_from: int | None = Field(None, alias="yearOfConstructionFrom")
    year_of_construction_to: int | None = Field(None, alias="yearOfConstructionTo")
    year_of_construction: int | None = Field(None, alias="yearOfConstruction")

    # -- Engine -------------------------------------------------------------
    motor_type: str | None = Field(None, alias="motorType")
    motor_type_descriptive: str | None = Field(None, alias="motorTypeDescriptive")
    fuel_type_id: int | None = Field(None, alias="fuelTypeId")
    fuel_type_name: str | None = Field(None, alias="fuelTypeName")
    fuel_type_name_english: str | None = Field(None, alias="fuelTypeNameEnglish")
    cylinder_capacity: int | None = Field(None, alias="cylinderCapacity")
    power_hp: int | None = Field(None, alias="powerHp")
    power_kw: int | None = Field(None, alias="powerKw")
    valve_count: int | None = Field(None, alias="valveCount")
    cylinder_count: int | None = Field(None, alias="cylinderCount")

    # -- Capacity / Weight --------------------------------------------------
    tonnage: float | None = Field(None, alias="tonnage")
    payload: float | None = Field(None, alias="payload")
    seating_capacity: int | None = Field(None, alias="seatingCapacity")

    # -- Images -------------------------------------------------------------
    image_doc_id: int | None = Field(None, alias="imageDocId")
    image_doc_id2: int | None = Field(None, alias="imageDocId2")
    image_doc_id3: int | None = Field(None, alias="imageDocId3")

    # -- VIO (Vehicle In Operation) data ------------------------------------
    vio_count: int | None = Field(None, alias="vioCount")
    vio_year: int | None = Field(None, alias="vioYear")

    # -- Technical details --------------------------------------------------
    axle_configuration_id: int | None = Field(None, alias="axleConfigurationId")
    body_type: str | None = Field(None, alias="bodyType")
    brake_system_type: str | None = Field(None, alias="brakeSystemType")
    transmission_type: str | None = Field(None, alias="transmissionType")
    climbing_capability: int | None = Field(None, alias="climbingCapability")
    engine_layout_id: int | None = Field(None, alias="engineLayoutId")
    engine_layout_name: str | None = Field(None, alias="engineLayoutName")
    tire_set: str | None = Field(None, alias="tireSet")

    # -- Sorting ------------------------------------------------------------
    sort_number: int | None = Field(None, alias="sortNumber")


class LinkageTargetResult(BaseModel):
    """Wraps a list of linkage targets with optional pagination metadata.

    Attributes:
        items: The list of linkage target details.
        total_matching_articles: Total matching count (if returned by API).
        max_allowed_page: Maximum page allowed by API pagination.
    """

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    items: list[LinkageTargetDetails] = Field(default_factory=list)
    total_matching_articles: int | None = Field(None, alias="totalMatchingArticles")
    max_allowed_page: int | None = Field(None, alias="maxAllowedPage")


class VehicleSearchCriteria(BaseModel):
    """Vehicle search result from ``getVehicleIdsByCriteria``.

    Returns summary data per matching vehicle — not full details.
    """

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    car_id: int | None = Field(None, alias="carId")
    manu_id: int | None = Field(None, alias="manuId")
    model_id: int | None = Field(None, alias="modelId")
    model_description: str | None = Field(None, alias="modelDescription")
    year_of_construction: int | None = Field(None, alias="yearOfConstruction")
    motor_type: str | None = Field(None, alias="motorType")
    fuel_type_id: int | None = Field(None, alias="fuelTypeId")
    cylinder_capacity_from: int | None = Field(None, alias="cylinderCapacityFrom")
    cylinder_capacity_to: int | None = Field(None, alias="cylinderCapacityTo")
    power_hp_from: int | None = Field(None, alias="powerHpFrom")
    power_hp_to: int | None = Field(None, alias="powerHpTo")


# ---------------------------------------------------------------------------
# VIN models
# ---------------------------------------------------------------------------


class VinDetails(BaseModel):
    """Vehicle data decoded from a VIN via ``getVehicleDataByVINExt``.

    Field presence varies by vehicle — all fields are ``Optional`` with
    ``extra="allow"`` to tolerate API additions.
    """

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    car_id: int | None = Field(None, alias="carId")
    manu_id: int | None = Field(None, alias="manuId")
    manu_name: str | None = Field(None, alias="manuName")
    model_id: int | None = Field(None, alias="modelId")
    model_name: str | None = Field(None, alias="modelName")
    type_number: str | None = Field(None, alias="typeNumber")
    year_of_construction: int | None = Field(None, alias="yearOfConstruction")
    motor_type: str | None = Field(None, alias="motorType")
    fuel_type_name: str | None = Field(None, alias="fuelTypeName")
    power_hp: int | None = Field(None, alias="powerHp")
    power_kw: int | None = Field(None, alias="powerKw")
    cylinder_capacity: int | None = Field(None, alias="cylinderCapacity")
    vin: str | None = Field(None, alias="vin")


class VinPart(BaseModel):
    """OE part reference returned by ``getPartsByVINExt``.

    Describes a single original-equipment part linked to a decoded VIN.
    All fields are ``Optional`` with ``extra="allow"``.
    """

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    article_id: int | None = Field(None, alias="articleId")
    article_number: str | None = Field(None, alias="articleNumber")
    brand_name: str | None = Field(None, alias="brandName")
    brand_no: int | None = Field(None, alias="brandNo")
    generic_article_id: int | None = Field(None, alias="genericArticleId")
    article_norm_name: str | None = Field(None, alias="articleNormName")
    oe_number: str | None = Field(None, alias="oeNumber")
    quantity: int | None = Field(None, alias="quantity")
    usage_type: str | None = Field(None, alias="usageType")


class AutoCompleteSuggestion(BaseModel):
    """Typeahead suggestion from ``getAutoCompleteSuggestions``.

    All fields are ``Optional`` with ``extra="allow"``.
    """

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    suggestion: str | None = Field(None, alias="suggestion")
    suggestion_type: str | None = Field(None, alias="suggestionType")
    link: str | None = Field(None, alias="link")


# ---------------------------------------------------------------------------
# Axle models
# ---------------------------------------------------------------------------


class AxleDetails(BaseModel):
    """Axle details returned by ``getAxleByIds2``.

    All fields are ``Optional`` with ``extra="allow"`` to tolerate API additions.
    """

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    axle_id: int | None = Field(None, alias="axleId")
    axle_description: str | None = Field(None, alias="axleDescription")
    brake_size_id: int | None = Field(None, alias="brakeSizeId")
    brake_size_description: str | None = Field(None, alias="brakeSizeDescription")
    body_type: str | None = Field(None, alias="bodyType")
    tonnage_from: float | None = Field(None, alias="tonnageFrom")
    tonnage_to: float | None = Field(None, alias="tonnageTo")
    year_of_construction: int | None = Field(None, alias="yearOfConstruction")
    image_doc_id: int | None = Field(None, alias="imageDocId")
    manu_id: int | None = Field(None, alias="manuId")
    manu_name: str | None = Field(None, alias="manuName")
    model_id: int | None = Field(None, alias="modelId")
    model_name: str | None = Field(None, alias="modelName")
    type_number: str | None = Field(None, alias="typeNumber")
    axle_key_number: str | None = Field(None, alias="axleKeyNumber")
    sort_number: int | None = Field(None, alias="sortNumber")


class AxleBrakeSize(BaseModel):
    """Brake size data returned by ``getAxleBrakeSizes``.

    All fields are ``Optional`` with ``extra="allow"``.
    """

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    brake_size_id: int | None = Field(None, alias="brakeSizeId")
    brake_size_description: str | None = Field(None, alias="brakeSizeDescription")
    axle_id: int | None = Field(None, alias="axleId")


class AxleKeyNumber(BaseModel):
    """Axle key-number record returned by ``getAxleKeyNumbers``.

    All fields are ``Optional`` with ``extra="allow"``.
    """

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    axle_key_number: str | None = Field(None, alias="axleKeyNumber")
    axle_key_number_description: str | None = Field(
        None,
        alias="axleKeyNumberDescription",
    )
    axle_id: int | None = Field(None, alias="axleId")
    manu_id: int | None = Field(None, alias="manuId")
    model_id: int | None = Field(None, alias="modelId")


# ---------------------------------------------------------------------------
# Motor / Engine models
# ---------------------------------------------------------------------------


class MotorDetails(BaseModel):
    """Motor/engine details returned by ``getMotorByIds2``.

    All fields are ``Optional`` with ``extra="allow"`` to tolerate API additions.
    """

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    motor_id: int | None = Field(None, alias="motorId")
    motor_code: str | None = Field(None, alias="motorCode")
    motor_description: str | None = Field(None, alias="motorDescription")
    fuel_type_id: int | None = Field(None, alias="fuelTypeId")
    fuel_type_name: str | None = Field(None, alias="fuelTypeName")
    cylinder_capacity: int | None = Field(None, alias="cylinderCapacity")
    power_hp: int | None = Field(None, alias="powerHp")
    power_kw: int | None = Field(None, alias="powerKw")
    year_of_construction: int | None = Field(None, alias="yearOfConstruction")
    manu_id: int | None = Field(None, alias="manuId")
    manu_name: str | None = Field(None, alias="manuName")
    model_id: int | None = Field(None, alias="modelId")
    model_name: str | None = Field(None, alias="modelName")
    type_number: str | None = Field(None, alias="typeNumber")
    image_doc_id: int | None = Field(None, alias="imageDocId")
    sort_number: int | None = Field(None, alias="sortNumber")
    cylinder_count: int | None = Field(None, alias="cylinderCount")
    valve_count: int | None = Field(None, alias="valveCount")
    engine_layout_id: int | None = Field(None, alias="engineLayoutId")
    engine_layout_name: str | None = Field(None, alias="engineLayoutName")


class MotorCriteria(BaseModel):
    """Motor/engine search criteria returned by ``getMotorIdsByManuIdCriteria2``.

    Returns summary data per matching motor — not full details.
    All fields are ``Optional`` with ``extra="allow"``.
    """

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    motor_id: int | None = Field(None, alias="motorId")
    manu_id: int | None = Field(None, alias="manuId")
    manu_name: str | None = Field(None, alias="manuName")
    model_id: int | None = Field(None, alias="modelId")
    model_name: str | None = Field(None, alias="modelName")
    fuel_type_id: int | None = Field(None, alias="fuelTypeId")
    fuel_type_name: str | None = Field(None, alias="fuelTypeName")
    cylinder_capacity_from: int | None = Field(None, alias="cylinderCapacityFrom")
    cylinder_capacity_to: int | None = Field(None, alias="cylinderCapacityTo")
    power_hp_from: int | None = Field(None, alias="powerHpFrom")
    power_hp_to: int | None = Field(None, alias="powerHpTo")
    power_kw_from: int | None = Field(None, alias="powerKwFrom")
    power_kw_to: int | None = Field(None, alias="powerKwTo")
    motor_code: str | None = Field(None, alias="motorCode")
    motor_description: str | None = Field(None, alias="motorDescription")
    year_of_construction: int | None = Field(None, alias="yearOfConstruction")
