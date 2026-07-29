# Spec: tecdoc-client-initial

> Delta specs for a greenfield Python client for the TecdocToCat Pegasus 3.0 JSON API.
> All 5 capabilities are NEW — no existing specs to reference.

---

## Capability 1: project-scaffold

### Purpose

Establish the project skeleton: build tooling, package layout, dependency pinning, and developer onboarding.

### Requirements

| ID | Requirement |
|----|-------------|
| RQ-1.1 | The project MUST be initialized with `uv init` and use `pyproject.toml` as the single source of truth for build config. |
| RQ-1.2 | `pyproject.toml` MUST declare runtime dependencies: `httpx>=0.28`, `pydantic>=2.10`. |
| RQ-1.3 | `pyproject.toml` MUST declare dev dependencies: `pytest`, `pytest-cov`, `ruff`, `mypy`, `pytest-asyncio`, `respx` (httpx mock). |
| RQ-1.4 | The package MUST live under `src/tecdoc_client/` (src-layout). |
| RQ-1.5 | `ruff check` and `mypy src/tecdoc_client/` MUST pass with zero errors on the initial scaffold. |
| RQ-1.6 | A `README.md` MUST exist with: installation, quickstart (sync + async), and API key setup. |

### Scenarios

#### Scenario: Fresh developer clones and runs tooling

**Given** a fresh clone of the repository
**When** the developer runs `uv sync`
**Then** all runtime and dev dependencies install without errors
**And** `uv run ruff check` exits 0
**And** `uv run mypy src/tecdoc_client/` exits 0

#### Scenario: Package is importable after scaffold

**Given** the scaffold is complete
**When** a user runs `python -c "import tecdoc_client"`
**Then** the import succeeds without errors
**And** `tecdoc_client.__version__` returns a valid version string

#### Scenario: README quickstart is reproducible

**Given** a valid Tecalliance API key in environment variable `TECDOC_API_KEY`
**When** a user copies the quickstart snippet from README.md and runs it
**Then** the script executes and prints API version info without errors

### Acceptance Criteria

- [ ] `uv sync` completes with zero errors
- [ ] `ruff check` and `mypy` pass clean
- [ ] `src/tecdoc_client/__init__.py` exists and is importable
- [ ] `README.md` contains sync and async quickstart examples
- [ ] `pyproject.toml` pins all required dependencies

---

## Capability 2: client-core

### Purpose

HTTP transport layer: authentication, request formatting, dual-envelope response normalization, retry with backoff, typed exceptions, and sync/async parity.

### Requirements

| ID | Requirement |
|----|-------------|
| RQ-2.1 | `TecdocClient` MUST accept `api_key: str`, `endpoint_url: str`, `provider: int`, `lang: str`, `country: str`, `article_country: str` as constructor parameters. |
| RQ-2.2 | Every HTTP request MUST include the header `X-API-Key: {api_key}`. |
| RQ-2.3 | Request bodies MUST be formatted as `{"operationName": {params}}` — the operation name is the top-level key wrapping all parameters. |
| RQ-2.4 | The client MUST normalize **Pattern A** responses (`{"data": {"array": [...]}}`) by extracting `data.array` and returning the inner list. |
| RQ-2.5 | The client MUST normalize **Pattern B** responses (direct arrays like `{"articles": [...]}`) by extracting the named array field. |
| RQ-2.6 | When the response `status` field is not 200, the client MUST raise `TecdocAPIError` with the status code and `statusText`. |
| RQ-2.7 | On HTTP 401/403, the client MUST raise `TecdocAuthError`. |
| RQ-2.8 | On HTTP 5xx, the client MUST retry up to `max_retries` times (default 3) with exponential backoff (base 0.5s, factor 2). |
| RQ-2.9 | The client MUST support both sync (`httpx.Client`) and async (`httpx.AsyncClient`) transports with the same service API. |
| RQ-2.10 | Request timeout MUST be configurable (default 30s) via `timeout` constructor parameter. |
| RQ-2.11 | Exception hierarchy: `TecdocError` (base) → `TecdocAuthError`, `TecdocAPIError`, `TecdocValidationError`. |
| RQ-2.12 | `TecdocValidationError` MUST be raised when Pydantic model validation fails on a response, wrapping the original `ValidationError`. |

### Scenarios

#### Scenario: Successful request with Pattern A envelope

**Given** a mock server returns `{"data": {"array": [{"carId": 1}]}, "status": 200, "statusText": null}`
**When** the client calls any operation that uses Pattern A
**Then** the normalized result is `[{"carId": 1}]` (the inner list extracted)

#### Scenario: Successful request with Pattern B envelope

**Given** a mock server returns `{"articles": [{"articleNumber": "ABC"}], "totalMatchingArticles": 1, "status": 200}`
**When** the client calls an operation that uses Pattern B
**Then** the normalized result extracts the `articles` array
**And** pagination metadata (`totalMatchingArticles`) is accessible

#### Scenario: API returns non-200 status in body

**Given** a mock server returns `{"status": 400, "statusText": "Invalid provider"}`
**When** the client sends a request
**Then** a `TecdocAPIError` is raised
**And** the exception message contains "Invalid provider" and status code 400

#### Scenario: Authentication failure

**Given** the API key is invalid
**When** the client sends any request
**And** the server responds with HTTP 401
**Then** a `TecdocAuthError` is raised
**And** the exception message contains the API key prefix (first 8 chars) for debugging

#### Scenario: Retry on 5xx then success

**Given** a mock server returns HTTP 500 on the first two calls, then HTTP 200 on the third
**When** the client sends a request
**Then** the client retries automatically
**And** the final result is returned successfully
**And** exactly 3 HTTP calls were made

#### Scenario: Retry exhaustion

**Given** `max_retries=3` and the server returns HTTP 500 on all calls
**When** the client sends a request
**Then** after 3 retries, a `TecdocAPIError` is raised
**And** the exception indicates all retries were exhausted

#### Scenario: Request timeout

**Given** `timeout=5` is configured
**When** the server does not respond within 5 seconds
**Then** a `TecdocError` wrapping `httpx.TimeoutException` is raised

#### Scenario: Pydantic validation failure on response

**Given** the server returns a response with unexpected field types (e.g., `carId` as string instead of int)
**When** the client attempts to parse the response into a Pydantic model
**Then** a `TecdocValidationError` is raised
**And** the original `pydantic.ValidationError` is accessible via `__cause__`

### Acceptance Criteria

- [ ] `X-API-Key` header present on every outgoing request
- [ ] Pattern A (`data.array`) and Pattern B (direct arrays) both normalize correctly
- [ ] `TecdocAuthError` raised on 401/403
- [ ] `TecdocAPIError` raised on non-200 status in response body
- [ ] Retry with exponential backoff on 5xx, configurable max_retries
- [ ] Sync and async clients share the same service interface
- [ ] Timeout is configurable and enforced
- [ ] Exception hierarchy is: `TecdocError` → `TecdocAuthError`, `TecdocAPIError`, `TecdocValidationError`

---

## Capability 3: pydantic-models

### Purpose

Typed Pydantic v2 models for all API request parameters and response entities across vehicle, article, reference, and catalog domains.

### Requirements

| ID | Requirement |
|----|-------------|
| RQ-3.1 | All model fields MUST be `Optional[...]` unless the XSD marks them as required (`minOccurs > 0`). |
| RQ-3.2 | Models MUST use `model_config = ConfigDict(populate_by_name=True)` and `Field(alias="camelCaseName")` to map Python `snake_case` attributes to API `camelCase` JSON keys. |
| RQ-3.3 | `LinkageTargetDetails` MUST include all 40+ fields from the XSD (lines 607-997): common fields, vehicle/PC fields, engine fields, CV fields, axle fields. |
| RQ-3.4 | `ArticleRecord` MUST include all fields from XSD lines 1591-1688: `article_number`, `mfr_id`, `mfr_name`, `misc`, `generic_articles`, `article_text`, `gtins`, `trade_numbers_details`, `oem_numbers`, `replaces_articles`, `replaced_by_articles`, `article_criteria`, `linkages`, `parts_list`, `accessory_list`, `pdfs`, `images`, `comparable_numbers`, `links`, `prices`, `search_query_matches`, `usage_numbers`, `ean_numbers`, `documents`, `has_oe_number`, `has_documents`, `has_prices`, `has_usage_number`. All nested array fields MUST reference their dedicated nested model type (e.g. `prices: list[ArticlePrice] | None`, `oem_numbers: list[OENumber] | None`). |
| RQ-3.5 | The following nested record types MUST each be a separate Pydantic model with `populate_by_name=True`, `extra="allow"`, and all fields `Optional` with `Field(alias="camelCase")`: `ArticlePrice`, `ArticleDocument`, `OENumber`, `UsageNumber`, `ArticleRef`, `EANumber`, `ArticleCriteria`, `ArticleLinkage`, `PartsListRecord`, `AccessoryListRecord`, `TradeNumber`, `ArticleText`, `GenericArticleRef`, `SearchQueryMatch`, `MiscArticleDataRecord`. |
| RQ-3.6 | Reference models MUST include: `Manufacturer` (manuId, manuName), `ModelSeries` (modelId, modelname, yearOfConstrFrom, yearOfConstrTo), `Brand` (dataSupplierId, mfrId, mfrName, addressDetails, dataSupplierStatus), `Language` (code, description), `Country` (code, description). |
| RQ-3.7 | Catalog models MUST include: `AssemblyGroupNode`, `ShortCut` (shortCutId, shortCutName), `GenericArticle` (genericArticleId, genericArticleDescription, assemblyGroupNodeId, assemblyGroupName). |
| RQ-3.8 | All models MUST serialize cleanly with `model_dump(by_alias=True, exclude_none=True)`. |
| RQ-3.9 | Models MUST preserve unknown fields gracefully (`extra="allow"`) to tolerate API additions without data loss. |
| RQ-3.10 | An `ArticleIncludeFlag` StrEnum MUST be defined in `enums.py` with 40+ members mapping Python names to API camelCase flag strings (e.g. `INCLUDE_PRICES = "includePrices"`, `INCLUDE_DOCUMENTS = "includeDocuments"`, `INCLUDE_OE_NUMBERS = "includeOENumbers"`). |

### Scenarios

#### Scenario: Parse LinkageTargetDetails from getLinkageTargets response

**Given** a JSON response containing a linkage target with `linkageTargetId`, `linkageTargetType`, `mfrName`, `vehicleModelSeriesName`, `horsePower`, `fuelType`
**When** parsed into `LinkageTargetDetails`
**Then** all present fields are accessible via snake_case attributes (`linkage_target_id`, `mfr_name`, `vehicle_model_series_name`, `horse_power`, `fuel_type`)
**And** absent fields return `None`

#### Scenario: Parse ArticleRecord with nested arrays

**Given** a JSON response with `articleNumber`, `mfrName`, and nested `oemNumbers: [{"refNumber": "12345"}]`, `prices: [{"price": 29.99, "currency": "EUR"}]`, `documents: [{"documentType": "TDS", "url": "https://..."}]`
**When** parsed into `ArticleRecord`
**Then** `article_record.article_number == "12345"` (alias mapping)
**And** `article_record.oem_numbers[0].ref_number == "12345"` (nested `OENumber` model)
**And** `article_record.prices[0].price == 29.99` (nested `ArticlePrice` model)
**And** `article_record.documents[0].document_type == "TDS"` (nested `ArticleDocument` model)

#### Scenario: Parse ArticleRecord with all optional nested types absent

**Given** a JSON response with only `articleNumber` and `mfrName` (no nested arrays)
**When** parsed into `ArticleRecord`
**Then** all nested list fields are `None`
**And** `article_record.article_number` and `article_record.mfr_name` are populated

#### Scenario: Unknown fields in nested models are tolerated

**Given** the API returns a new field `futureNestedField` inside `prices`
**When** the response is parsed
**Then** parsing succeeds without error (`extra="allow"` on all nested models)

#### Scenario: Round-trip serialization excludes None fields

**Given** a `VehicleSummary` with only `car_id=123` and `mfr_name="BMW"` set
**When** serialized with `model_dump(by_alias=True, exclude_none=True)`
**Then** the output contains only `{"carId": 123, "mfrName": "BMW"}`
**And** all other fields are excluded

#### Scenario: Unknown fields in API response are ignored

**Given** the API returns a new field `futureField` not in the model
**When** the response is parsed into the Pydantic model
**Then** parsing succeeds without error
**And** `futureField` is silently ignored

#### Scenario: All nested models parse from real API fixture

**Given** a JSON fixture containing all nested array types populated
**When** parsed into `ArticleRecord`
**Then** each nested list is correctly typed (e.g. `list[ArticleCriteria]`, `list[ArticleLinkage]`)
**And** no validation errors occur

#### Scenario: Round-trip serialization of nested models

**Given** an `ArticleCriteria` with `criteria_name="Diameter"`, `criteria_value="200"`, `criteria_unit="mm"`
**When** serialized with `model_dump(by_alias=True, exclude_none=True)`
**Then** output is `{"criteriaName": "Diameter", "criteriaValue": "200", "criteriaUnit": "mm"}`

#### Scenario: Enum value serializes to API flag name

**Given** `flag = ArticleIncludeFlag.INCLUDE_PRICES`
**When** `flag.value` is accessed
**Then** the value is `"includePrices"`

#### Scenario: All 40+ flags are defined

**Given** the `ArticleIncludeFlag` enum
**When** `len(ArticleIncludeFlag)` is evaluated
**Then** the result is ≥ 40

#### Scenario: camelCase alias maps to snake_case attribute

**Given** JSON input `{"yearOfConstrFrom": 2020, "yearOfConstrTo": 2024}`
**When** parsed into `ModelSeries`
**Then** `model.year_of_constr_from == 2020`
**And** `model.year_of_constr_to == 2024`

### Acceptance Criteria

- [ ] All fields `Optional` unless XSD requires them
- [ ] `snake_case` Python attrs map to `camelCase` JSON via `Field(alias=...)`
- [ ] `LinkageTargetDetails` has 40+ fields covering all target types
- [ ] `ArticleRecord` has all 20+ nested array fields
- [ ] All nested record types are separate Pydantic models
- [ ] `model_dump(by_alias=True, exclude_none=True)` produces clean camelCase JSON
- [ ] `extra="allow"` on all models
- [ ] Models parse from real API response fixtures without errors

---

## Capability 4: vehicle-search

### Purpose

Three vehicle search operations: universal linkage target search, vehicle detail retrieval, and criteria-based vehicle filtering.

### Requirements

| ID | Requirement |
|----|-------------|
| RQ-4.1 | `get_linkage_targets(linkage_target_type, search_term, ...)` MUST call the `getLinkageTargets` API operation. |
| RQ-4.2 | `get_linkage_targets` MUST support all 12 linkage target types (vehicles, engines, axles, CVs, HCVs, etc.) via a `LinkageTargetType` enum. |
| RQ-4.3 | `get_linkage_targets` MUST support pagination parameters (`page`, `per_page`) and return `total_matching_articles` and `max_allowed_page` from the response. |
| RQ-4.4 | `get_linkage_targets` MUST return a list of `LinkageTargetDetails` models. |
| RQ-4.5 | `get_vehicle_by_ids(car_ids: list[int])` MUST call `getVehicleByIds3` with the `carIds` parameter wrapped in `integerList` format (`{"array": [id1, id2, ...]}`). |
| RQ-4.6 | `get_vehicle_by_ids` MUST return a list of vehicle detail models parsed from the Pattern A response. |
| RQ-4.7 | `get_vehicle_ids_by_criteria(manu_id, ...)` MUST call `getVehicleIdsByCriteria` and support filters: `manu_id`, `model_id`, `year_from`, `year_to`, `fuel_type`, `power_hp_from`, `power_hp_to`, `capacity_cc_from`, `capacity_cc_to`. |
| RQ-4.8 | `get_vehicle_ids_by_criteria` MUST return a list of vehicle summary models (carId, manuName, modelName, yearOfConstrFrom, yearOfConstrTo). |
| RQ-4.9 | All three methods MUST be available on both `TecdocClient` (sync) and `AsyncTecdocClient` (async). |
| RQ-4.10 | The `integerList` wrapping (`{"array": [...]}`) MUST be handled transparently by the service layer — callers pass `list[int]`, not the wrapper. |

### Scenarios

#### Scenario: Search linkage targets by text

**Given** a mock server returns `{"linkageTargets": [...], "totalMatchingArticles": 42, "maxAllowedPage": 5, "status": 200}`
**When** `client.get_linkage_targets(linkage_target_type="vehicles", search_term="BMW 3 Series")` is called
**Then** the API receives `{"getLinkageTargets": {"linkageTargetType": "vehicles", "searchTerm": "BMW 3 Series", ...}}`
**And** the result is a list of `LinkageTargetDetails` with 42 total matching
**And** `max_allowed_page == 5` is accessible on the result

#### Scenario: Pagination parameters forwarded correctly

**Given** the caller requests `page=3, per_page=20`
**When** `get_linkage_targets` is called
**Then** the request body includes `"page": 3, "perPage": 20`

#### Scenario: Get vehicle details by IDs

**Given** `car_ids = [100, 200, 300]`
**When** `client.get_vehicle_by_ids(car_ids)` is called
**Then** the request body contains `{"getVehicleByIds3": {"carIds": {"array": [100, 200, 300]}}}`
**And** the response is parsed into a list of vehicle detail models

#### Scenario: Vehicle criteria search with multiple filters

**Given** the caller provides `manu_id=14, year_from=2018, year_to=2024, fuel_type="Diesel"`
**When** `get_vehicle_ids_by_criteria` is called
**Then** the request body includes all four filter parameters
**And** the result is a list of vehicle summaries matching the criteria

#### Scenario: Empty result set

**Given** the search term matches no vehicles
**When** `get_linkage_targets` is called
**Then** an empty list is returned
**And** `total_matching_articles == 0`

#### Scenario: Linkage target type enum validation

**Given** an invalid linkage target type string `"invalid_type"`
**When** passed to `get_linkage_targets`
**Then** a `ValueError` or `TecdocValidationError` is raised before the HTTP call is made

### Acceptance Criteria

- [ ] `get_linkage_targets` supports all 12 linkage target types via enum
- [ ] Pagination params (`page`, `per_page`) forwarded in request body
- [ ] Response metadata (`total_matching_articles`, `max_allowed_page`) accessible
- [ ] `get_vehicle_by_ids` wraps `car_ids` in `integerList` format transparently
- [ ] `get_vehicle_ids_by_criteria` supports all documented filter parameters
- [ ] All three methods work on both sync and async clients
- [ ] Invalid enum values rejected before HTTP call

---

## Capability 5: reference-data

### Purpose

Six reference data operations that provide the lookup tables required to use the rest of the API: manufacturers, model series, brands, languages, countries, and version info.

### Requirements

| ID | Requirement |
|----|-------------|
| RQ-5.1 | `get_manufacturers(modifier=None)` MUST call `getManufacturers` and return a list of `Manufacturer` models (`manu_id`, `manu_name`). |
| RQ-5.2 | `get_manufacturers` MUST support an optional `favored_list` parameter (country code) that filters manufacturers by market. |
| RQ-5.3 | `get_model_series(manu_id: int)` MUST call `getModelSeries` and return a list of `ModelSeries` models (`model_id`, `modelname`, `year_of_constr_from`, `year_of_constr_to`). |
| RQ-5.4 | `get_brands()` MUST call `getBrands` and return a list of `Brand` models. |
| RQ-5.5 | `get_languages()` MUST call `getLanguages` and return a list of `Language` models (`code`, `description`). |
| RQ-5.6 | `get_countries()` MUST call `getCountries` and return a list of `Country` models (`code`, `description`). |
| RQ-5.7 | `get_version()` MUST call `getVersion` and return a `VersionInfo` model with `supplier_data_version`, `reference_data_version`, `build_date`, `build_version`. |
| RQ-5.8 | All six methods MUST be available on both sync and async clients. |
| RQ-5.9 | All reference data operations use Pattern A envelope (`data.array`) and MUST be normalized by the envelope handler. |
| RQ-5.10 | Default parameters (`provider`, `lang`, `country`) from the client constructor MUST be injected automatically into every request. |

### Scenarios

#### Scenario: Fetch all manufacturers

**Given** a mock server returns `{"data": {"array": [{"manuId": 14, "manuName": "BMW"}]}, "status": 200}`
**When** `client.get_manufacturers()` is called
**Then** the request includes default `provider`, `lang`, `country` from constructor
**And** the result is `[Manufacturer(manu_id=14, manu_name="BMW")]`

#### Scenario: Fetch manufacturers with favored list filter

**Given** the caller passes `favored_list="DE"`
**When** `get_manufacturers(favored_list="DE")` is called
**Then** the request body includes `"favoredList": "DE"`
**And** only German-market manufacturers are returned

#### Scenario: Fetch model series for a manufacturer

**Given** `manu_id=14` (BMW)
**When** `client.get_model_series(manu_id=14)` is called
**Then** the request body contains `{"getModelSeries": {"manuId": 14, ...}}`
**And** the result includes entries like `ModelSeries(model_id=623, modelname="3 Series", year_of_constr_from=2018, year_of_constr_to=2024)`

#### Scenario: Fetch API version info

**Given** a mock server returns `{"data": {"array": [{"supplierDataVersion": "2025.01", "referenceDataVersion": "2025.01.15"}]}, "status": 200}`
**When** `client.get_version()` is called
**Then** the result is a `VersionInfo` with `supplier_data_version="2025.01"` and `reference_data_version="2025.01.15"`

#### Scenario: Default parameters injected automatically

**Given** client constructed with `provider=10, lang="en", country="DE"`
**When** any reference data method is called without explicit params
**Then** the request body includes `"provider": 10, "lang": "en", "country": "DE"`

#### Scenario: Empty reference data response

**Given** the server returns `{"data": {"array": []}, "status": 200}`
**When** any reference data method is called
**Then** an empty list is returned (not `None`)

### Acceptance Criteria

- [ ] All 6 operations return typed Pydantic models
- [ ] `get_manufacturers` supports `favored_list` filter
- [ ] Default constructor params (`provider`, `lang`, `country`) auto-injected
- [ ] Pattern A envelope normalization applied to all reference data responses
- [ ] Empty responses return `[]`, not `None`
- [ ] All methods work on both sync and async clients
- [ ] `get_version` returns data version and build info

---

## Cross-Cutting Concerns

### Risk Flags

| Risk | Mitigation in Spec |
|------|-------------------|
| Dual response envelope edge cases | RQ-2.4/2.5 + Scenario: Pattern A & B parsing. Log unrecognized envelopes. |
| Fields present only for certain `linkageTargetType` values | RQ-3.1 (all `Optional`) + RQ-3.3 (all 40+ fields on one model). |
| 10K pagination limit | RQ-4.3 surfaces `max_allowed_page`. Phase 1 does NOT auto-paginate. |
| `integerList` wrapping | RQ-4.10 — transparent to callers. |
| Null fields in responses | RQ-3.1 (`Optional`) + RQ-3.8 (`exclude_none=True`). |

### Pagination Note (Phase 1)

Phase 1 surfaces pagination metadata (`total_matching_articles`, `max_allowed_page`) but does NOT implement automatic pagination traversal. Callers must manually iterate pages. This is a deliberate scope boundary — auto-pagination is Phase 2.

### Sync/Async Parity

Every service method MUST have both a sync and async variant. The recommended pattern is a shared `_base_service.py` with internal methods that accept an `httpx` transport, plus `VehicleService` (sync) and `AsyncVehicleService` (async) wrappers. Alternatively, a single service class with methods that detect the transport type.

---

## Capability 6: article-search

### Purpose

Six article search operations covering flagship search, vehicle-linked articles, direct lookup, parts lists, accessories, and linkage targets. All operations return typed `ArticleRecord` (or related) models and support both sync and async clients.

### Requirements

| ID | Requirement |
|----|-------------|
| RQ-6.1 | `get_articles` MUST call the `getArticles` API operation and return a list of `ArticleRecord` models. |
| RQ-6.2 | `get_articles` MUST accept 40+ boolean include flags via an `ArticleIncludeFlag` StrEnum (e.g. `INCLUDE_PRICES`, `INCLUDE_DOCUMENTS`, `INCLUDE_OE_NUMBERS`, `INCLUDE_CRITERIA`, `INCLUDE_LINKAGES`, `INCLUDE_PARTS_LIST`, `INCLUDE_ACCESSORY_LIST`). |
| RQ-6.3 | `get_articles` MUST support multiple search criteria: `article_number`, `mfr_id`, `generic_article_id`, `number_type`, `search_exact`, `brand_id`, and `lang`. |
| RQ-6.4 | `get_articles` MUST support pagination (`page`, `per_page`) and return `total_matching_articles` and `max_allowed_page` from the Pattern B response envelope. |
| RQ-6.5 | `get_articles` MUST use `_request_raw` to access pagination metadata alongside the normalized article array. |
| RQ-6.6 | `get_assigned_articles_by_ids6` MUST call `getAssignedArticlesByIds6` and accept `car_id` + `article_id` pairs wrapped via `build_array_param`. |
| RQ-6.7 | `get_assigned_articles_by_ids6` MUST support two modes: `overview` (basic fields) and `detail` (full nested data via include flags). |
| RQ-6.8 | `get_assigned_articles_by_ids6` MUST accept an `include_flags` parameter (list of `ArticleIncludeFlag`) that is serialized as individual boolean keys in the request. |
| RQ-6.9 | `get_direct_articles_by_ids6` MUST call `getDirectArticlesByIds6` with a list of article IDs. |
| RQ-6.10 | `get_direct_articles_by_ids6` MUST auto-split input lists exceeding 25 IDs into multiple sequential API calls and concatenate results. |
| RQ-6.11 | `get_direct_articles_by_ids6` MUST accept `include_flags` (list of `ArticleIncludeFlag`) and serialize them identically to RQ-6.8. |
| RQ-6.12 | `get_article_part_list` MUST call `getArticlePartList` with `article_id` and `article_link_id` and return a list of `PartsListRecord` models. |
| RQ-6.13 | `get_article_accessory_list4` MUST call `getArticleAccessoryList4` with `article_id` and `article_link_id` and return a list of `AccessoryListRecord` models. |
| RQ-6.14 | `get_article_linked_all_linking_target3` MUST call `getArticleLinkedAllLinkingTarget3` and return a list of `LinkageTargetDetails` models with pagination support. |
| RQ-6.15 | `get_article_linked_all_linking_target4` MUST call `getArticleLinkedAllLinkingTarget4` (extended variant) with the same signature and return type as RQ-6.14. |
| RQ-6.16 | All six operations MUST be available on both `ArticleService` (sync) and `AsyncArticleService` (async). |
| RQ-6.17 | The existing `search_articles` stub MUST remain unchanged and continue to work. |
| RQ-6.18 | `ArticleIncludeFlag` MUST be a StrEnum with 40+ members matching the API's boolean flag names (e.g. `"includePrices"`, `"includeDocuments"`). |

### Scenarios

#### Scenario: getArticles with overview flags

**Given** a mock server returns `{"articles": [{...}], "totalMatchingArticles": 100, "maxAllowedPage": 10, "status": 200}`
**When** `get_articles(article_number="ABC", include_flags=[ArticleIncludeFlag.INCLUDE_PRICES])` is called with `page=1, per_page=20`
**Then** the request body includes `"includePrices": true` and `"page": 1, "perPage": 20`
**And** the result is a list of `ArticleRecord` with `total_matching_articles == 100` and `max_allowed_page == 10`

#### Scenario: getArticles with detail flags returns nested data

**Given** a mock server returns articles with nested `prices`, `documents`, `oeNumbers` arrays
**When** `get_articles` is called with `INCLUDE_PRICES`, `INCLUDE_DOCUMENTS`, `INCLUDE_OE_NUMBERS`
**Then** each `ArticleRecord` has populated `prices`, `documents`, and `oe_numbers` lists
**And** nested items are parsed into their respective models (`ArticlePrice`, `ArticleDocument`, `OENumber`)

#### Scenario: getAssignedArticlesByIds6 in overview mode

**Given** `pairs = [(car_id=100, article_id=200)]`
**When** `get_assigned_articles_by_ids6(pairs, mode="overview")` is called
**Then** the request body contains `"articleIdPairs": {"array": [{"carId": 100, "articleId": 200}]}`
**And** the result is a list of `ArticleRecord` with basic fields only

#### Scenario: getAssignedArticlesByIds6 in detail mode with include flags

**Given** `pairs = [(car_id=100, article_id=200)]` and `include_flags=[INCLUDE_CRITERIA, INCLUDE_LINKAGES]`
**When** `get_assigned_articles_by_ids6(pairs, mode="detail", include_flags=...)` is called
**Then** the request body includes `"includeCriteria": true, "includeLinkages": true`
**And** the result contains nested `criteria` and `linkages` data

#### Scenario: getDirectArticlesByIds6 with ≤25 IDs

**Given** `article_ids = [1, 2, 3, ..., 25]` (exactly 25)
**When** `get_direct_articles_by_ids6(article_ids)` is called
**Then** exactly one API call is made
**And** the request body contains `"articleIds": {"array": [1, 2, ..., 25]}`

#### Scenario: getDirectArticlesByIds6 auto-splits >25 IDs

**Given** `article_ids = list(range(1, 51))` (50 IDs)
**When** `get_direct_articles_by_ids6(article_ids)` is called
**Then** two API calls are made: first with IDs 1-25, second with IDs 26-50
**And** the returned list is the concatenation of both responses

#### Scenario: getDirectArticlesByIds6 boundary — 26 IDs

**Given** `article_ids = list(range(1, 27))` (26 IDs)
**When** `get_direct_articles_by_ids6(article_ids)` is called
**Then** two API calls are made: first with 25 IDs, second with 1 ID
**And** the total result count is 26 (or fewer if some are not found)

#### Scenario: getArticlePartList returns assembly components

**Given** a mock server returns `{"data": {"array": [{"partId": 1, "partName": "Bolt"}]}}`
**When** `get_article_part_list(article_id=100, article_link_id=200)` is called
**Then** the request body contains `"articleId": 100, "articleLinkId": 200`
**And** the result is a list of `PartsListRecord` models

#### Scenario: getArticleAccessoryList4 returns accessories

**Given** a mock server returns accessory data with `accessoryId`, `accessoryName`, `accessoryNumber`
**When** `get_article_accessory_list4(article_id=100, article_link_id=200)` is called
**Then** the result is a list of `AccessoryListRecord` models

#### Scenario: getArticleLinkedAllLinkingTarget3 with pagination

**Given** a mock server returns linkage targets with `totalMatchingArticles: 50`
**When** `get_article_linked_all_linking_target3(article_id=100, page=2, per_page=10)` is called
**Then** the request includes `"page": 2, "perPage": 10`
**And** the result includes pagination metadata

#### Scenario: Empty result returns empty list

**Given** the API returns an empty array for any article search operation
**When** the operation is called
**Then** the result is `[]` (not `None`)

#### Scenario: Existing search_articles stub unchanged

**Given** the Phase 1 `search_articles` method exists
**When** `search_articles(article_number="XYZ")` is called
**Then** it still calls `getArticleDirectSearchAllNumbersWithState` and returns `list[ArticleSummary]`
**And** no existing behavior is broken

### Acceptance Criteria

- [ ] `get_articles` returns typed `ArticleRecord` with correct pagination metadata
- [ ] `get_assigned_articles_by_ids6` handles both overview and detail mode
- [ ] `get_direct_articles_by_ids6` auto-chunks >25 IDs transparently
- [ ] `ArticleIncludeFlag` has 40+ StrEnum members mapping to API flag names
- [ ] All 6 operations work on both sync and async clients
- [ ] Existing `search_articles` stub continues to work unchanged
