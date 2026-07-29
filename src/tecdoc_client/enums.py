"""API constants and enumerations for TecdocToCat Pegasus 3.0."""

from enum import Enum, StrEnum

# Default API call parameters
PROVIDER = 10
ARTICLE_COUNTRY = "DE"
LANG = "en"
COUNTRY = "DE"
COUNTRY_GROUP_FLAG = False
COUNTRIES_CAR_SELECTION = "DE"


class LinkageTargetType(StrEnum):
    """Target type for vehicle/linkage searches."""

    PC = "P"  # Passenger car
    LCV = "L"  # Light commercial vehicle
    CV = "O"  # Commercial vehicle
    PC_LCV = "P"  # Passenger car + light commercial vehicle
    AXLE = "A"  # Axle
    MOTOR = "M"  # Motor / engine
    BODY_TYPE = "K"  # Body type
    UNIVERSAL = "U"  # Universal
    HC = "C"  # Heavy Commercial
    BUS = "B"  # Bus
    TRAILER = "T"  # Trailer
    HGV = "H"  # Heavy Goods Vehicle


class FavoredList(Enum):
    """Favored list filter for manufacturer queries."""

    ALL = None  # no filter
    FAVORED_ONLY = 1
    NON_FAVORED = 0


class CountryGroupFlag(Enum):
    """Country group filter flag."""

    ALL = False  # All countries
    EUROPEAN = True  # European countries only


class ArticleIncludeFlag(StrEnum):
    """Boolean include flags for article search operations.

    Each member maps to a camelCase API parameter whose presence
    as ``True`` in the request body signals that the corresponding
    nested data should be included in the response.
    """

    # -- Core data ----------------------------------------------------------
    INCLUDE_BASIC_DATA = "includeBasicData"
    INCLUDE_INFO = "includeInfo"
    INCLUDE_ARTICLE_DATA = "includeArticleData"

    # -- Nested detail blocks -----------------------------------------------
    INCLUDE_PRICES = "includePrices"
    INCLUDE_DOCUMENTS = "includeDocuments"
    INCLUDE_OE_NUMBERS = "includeOENumbers"
    INCLUDE_USAGE_NUMBERS = "includeUsageNumbers"
    INCLUDE_REPLACED_NUMBERS = "includeReplacedNumbers"
    INCLUDE_REPLACED_BY_NUMBERS = "includeReplacedByNumbers"
    INCLUDE_EAN_NUMBERS = "includeEANNumbers"
    INCLUDE_CRITERIA = "includeCriteria"
    INCLUDE_LINKAGES = "includeLinkages"
    INCLUDE_PARTS_LIST = "includePartsList"
    INCLUDE_ACCESSORY_LIST = "includeAccessoryList"
    INCLUDE_TRADE_NUMBERS = "includeTradeNumbers"
    INCLUDE_MAIN_ARTICLES = "includeMainArticles"
    INCLUDE_ACCESSORIES = "includeAccessories"
    INCLUDE_GENERIC_ARTICLES = "includeGenericArticles"
    INCLUDE_IMAGES = "includeImages"
    INCLUDE_THUMBNAILS = "includeThumbnails"
    INCLUDE_TEXT = "includeText"
    INCLUDE_NORM_NAME = "includeNormName"

    # -- Metadata & enrichment ----------------------------------------------
    INCLUDE_MFR_INFO = "includeMfrInfo"
    INCLUDE_BRAND_INFO = "includeBrandInfo"
    INCLUDE_ARTICLE_STATE = "includeArticleState"
    INCLUDE_ARTICLE_STATUS = "includeArticleStatus"
    INCLUDE_ARTICLE_ATTRIBUTES = "includeArticleAttributes"
    INCLUDE_ARTICLE_LINK_ID = "includeArticleLinkId"
    INCLUDE_GENERIC_ARTICLE_ID = "includeGenericArticleId"
    INCLUDE_SEARCH_QUERY_MATCH = "includeSearchQueryMatch"
    INCLUDE_MISC_DATA = "includeMiscData"
    INCLUDE_COUNTRY_LIMITS = "includeCountryLimits"
    INCLUDE_ENRICHMENT_DATA = "includeEnrichmentData"
    INCLUDE_ASSEMBLY_GROUP = "includeAssemblyGroup"
    INCLUDE_SC5_DATA = "includeSC5Data"

    # -- Supply chain -------------------------------------------------------
    INCLUDE_PACKING_UNIT = "includePackingUnit"
    INCLUDE_QUANTITY_PER_PACKAGE = "includeQuantityPerPackage"
    INCLUDE_ARTICLE_NUMBERS = "includeArticleNumbers"
    INCLUDE_SUPPLIER_DATA = "includeSupplierData"
    INCLUDE_REPLACED_ARTICLES = "includeReplacedArticles"
    INCLUDE_REPLACED_BY_ARTICLES = "includeReplacedByArticles"


class ArticleDetailMode(StrEnum):
    """Mode for assigned-article lookups."""

    OVERVIEW = "overview"
    DETAIL = "detail"
