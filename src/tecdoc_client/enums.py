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


class FavoredList(Enum):
    """Favored list filter for manufacturer queries."""

    ALL = None  # no filter
    FAVORED_ONLY = 1
    NON_FAVORED = 0


class CountryGroupFlag(Enum):
    """Country group filter flag."""

    ALL = False  # All countries
    EUROPEAN = True  # European countries only
