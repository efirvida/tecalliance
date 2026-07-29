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
| RQ-3.4 | `ArticleRecord` MUST include all fields from XSD lines 1591-1688: `article_number`, `mfr_id`, `mfr_name`, `misc`, `generic_articles`, `article_text`, `gtins`, `trade_numbers_details`, `oem_numbers`, `replaces_articles`, `replaced_by_articles`, `article_criteria`, `linkages`, `parts_list`, `accessory_list`, `pdfs`, `images`, `comparable_numbers`, `links`, `prices`, `search_query_matches`. |
| RQ-3.5 | Nested record types (`ArticleRefRecord`, `CriteriaRecord`, `GenericArticleRecord`, `PriceRecord`, `ImageRecord`, `PDFRecord`, `TradeNumberDetailsRecord`, `AccessoryListRecord`, `PartsListRecord`, `ArticleLinkageRecord`, `ArticleTextRecord`, `MiscArticleDataRecord`, `LinkRecord`, `SearchQueryMatch`) MUST each be separate Pydantic models. |
| RQ-3.6 | Reference models MUST include: `Manufacturer` (manuId, manuName), `ModelSeries` (modelId, modelname, yearOfConstrFrom, yearOfConstrTo), `Brand` (dataSupplierId, mfrId, mfrName, addressDetails, dataSupplierStatus), `Language` (code, description), `Country` (code, description). |
| RQ-3.7 | Catalog models MUST include: `AssemblyGroupNode`, `ShortCut` (shortCutId, shortCutName), `GenericArticle` (genericArticleId, genericArticleDescription, assemblyGroupNodeId, assemblyGroupName). |
| RQ-3.8 | All models MUST serialize cleanly with `model_dump(by_alias=True, exclude_none=True)`. |
| RQ-3.9 | Models MUST preserve unknown fields gracefully (`extra="allow"`) to tolerate API additions without data loss. |

### Scenarios

#### Scenario: Parse LinkageTargetDetails from getLinkageTargets response

**Given** a JSON response containing a linkage target with `linkageTargetId`, `linkageTargetType`, `mfrName`, `vehicleModelSeriesName`, `horsePower`, `fuelType`
**When** parsed into `LinkageTargetDetails`
**Then** all present fields are accessible via snake_case attributes (`linkage_target_id`, `mfr_name`, `vehicle_model_series_name`, `horse_power`, `fuel_type`)
**And** absent fields return `None`

#### Scenario: Parse ArticleRecord with nested arrays

**Given** a JSON response with `articleNumber`, `mfrName`, and nested `oemNumbers: [{"refNumber": "12345"}]`
**When** parsed into `ArticleRecord`
**Then** `article_record.article_number == "12345"` (alias mapping)
**And** `article_record.oem_numbers[0].ref_number == "12345"` (nested model parsed)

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
