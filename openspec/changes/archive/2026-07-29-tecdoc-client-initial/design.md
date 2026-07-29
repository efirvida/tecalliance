# Design: Python Client for TecdocToCat Pegasus 3.0 JSON API

## Technical Approach

Layered library: `TecdocClient` (public facade) → domain services (`VehicleService`, `ReferenceService`) → `BaseService` (HTTP transport + envelope normalization) → `httpx`. Pydantic v2 models map `camelCase` JSON to `snake_case` Python. All API responses pass through a dual-pattern envelope normalizer.

## Architecture Decisions

| # | Decision | Options | Chosen | Rationale |
|---|----------|---------|--------|-----------|
| 1 | Sync/async parity | (a) single class detects transport, (b) `VehicleService` + `AsyncVehicleService` wrappers | **(b)** | Separate classes keep signatures explicit; shared internal `_request` / `_request_async` in `BaseService`. No runtime transport detection. |
| 2 | Retry transport | (a) `httpx.HTTPTransport(retries=...)`, (b) manual loop with `tenacity` | **(a)** | httpx 0.28+ built-in retry with exponential backoff; zero extra dependency for Phase 1. |
| 3 | `integerList` wrapping | (a) callers pass `{"array": [...]}`, (b) transparent in `_build_request_body` | **(b)** | Per RQ-4.10: callers always pass `list[int]`. Base service wraps when param meta declares `wraps_integer_list=True`. |
| 4 | Envelope array field detection for Pattern B | (a) config per operation, (b) heuristic (first key ending in `s` that is a list) | **(b)** | Pattern B responses have one primary list field (`articles`, `linkageTargets`). Heuristic works for all known operations; config only as fallback escape hatch. |
| 5 | Model `extra` | (a) `forbid`, (b) `ignore`, (c) `allow` | **(c)** | Per RQ-3.9: API adds fields silently. `extra="allow"` preserves unknown fields in `model_extra` dict without breaking deserialization. |

## File Changes

| File | Action | Description |
|------|--------|-------------|
| `src/tecdoc_client/__init__.py` | Create | Package root; exports `TecdocClient`, `AsyncTecdocClient`, exception classes, `__version__` |
| `src/tecdoc_client/client.py` | Create | `TecdocClient` — composes domain services; `AsyncTecdocClient` — async counterpart |
| `src/tecdoc_client/exceptions.py` | Create | `TecdocError` → `TecdocAuthError`, `TecdocAPIError`, `TecdocValidationError` |
| `src/tecdoc_client/enums.py` | Create | `LinkageTargetType` (12 values), `Provider` default, article include flags enum |
| `src/tecdoc_client/utils.py` | Create | `normalize_envelope()`: Pattern A/B detection; `to_camel()` helper |
| `src/tecdoc_client/models/vehicle.py` | Create | `LinkageTargetDetails` (40+ fields), `VehicleSummary`, `VehicleDetail` |
| `src/tecdoc_client/models/article.py` | Create | `ArticleRecord` + 20 nested record types (`ArticleRefRecord`, `CriteriaRecord`, etc.) |
| `src/tecdoc_client/models/reference.py` | Create | `Manufacturer`, `ModelSeries`, `Brand`, `Language`, `Country`, `VersionInfo` |
| `src/tecdoc_client/models/catalog.py` | Create | `ShortCut`, `GenericArticle`, `AssemblyGroupNode` |
| `src/tecdoc_client/services/base.py` | Create | `BaseService` — HTTP POST, auth header, retry, envelope normalize, Pydantic parse |
| `src/tecdoc_client/services/vehicle_service.py` | Create | `VehicleService` / `AsyncVehicleService` — `get_linkage_targets`, `get_vehicle_by_ids`, `get_vehicle_ids_by_criteria` |
| `src/tecdoc_client/services/reference_service.py` | Create | `ReferenceService` / `AsyncReferenceService` — `get_manufacturers`, `get_model_series`, `get_brands`, `get_languages`, `get_countries`, `get_version` |

## Sequence Diagram: get_manufacturers() (sync)

```
Client                TecdocClient        ReferenceService       BaseService          httpx
  |                        |                      |                    |                 |
  |-.get_manufacturers()-->|                      |                    |                 |
  |                        |-.get_manufacturers()->|                    |                 |
  |                        |                      |-._request(         |                 |
  |                        |                      |  "getManufacturers",|                 |
  |                        |                      |  {...})------------>|                 |
  |                        |                      |                    |-.POST()-------->|
  |                        |                      |                    |<-200 + JSON-----|
  |                        |                      |                    |-normalize_envelope()
  |                        |                      |                    | - detect Pattern A
  |                        |                      |                    | - extract data.array
  |                        |                      |                    |-parse-> Manufacturer[]
  |                        |                      |<-list[Manufacturer]|                 |
  |                        |<-list[Manufacturer]--|                    |                 |
  |<-[Manufacturer(...)...]|                      |                    |                 |
```

## Sequence Diagram: Error Flow (401 → TecdocAuthError)

```
  Client → BaseService → httpx.POST → server returns 401
                                              |
                                   BaseService inspects status_code
                                     401 → raises TecdocAuthError
                                       message includes key prefix (first 8 chars)
```

## Data Model Design

**Convention**: `snake_case` Python attrs → `Field(alias="camelCase")` → JSON. All fields `Optional[...]` per XSD `minOccurs=0`.

**Base config** applied to every model:
```python
model_config = ConfigDict(populate_by_name=True, extra="allow")
```

**Key models**:

| Model | Key Fields |
|-------|-----------|
| `LinkageTargetDetails` | `linkage_target_id`, `linkage_target_type`, `mfr_name`, `description`, `vehicle_model_series_name`, `horse_power`, `fuel_type`, `tonnage`... (+40 total) |
| `Manufacturer` | `manu_id: int`, `manu_name: str` |
| `ModelSeries` | `model_id: int`, `modelname: str`, `year_of_constr_from: int`, `year_of_constr_to: int` |
| `VersionInfo` | `supplier_data_version: str`, `reference_data_version: str`, `build_date: str`, `build_version: str` |

Serialization: `model_dump(by_alias=True, exclude_none=True)` — only populated fields in camelCase.

## Error Handling Strategy

```
TecdocError (base)
├── TecdocAuthError       — HTTP 401/403
├── TecdocAPIError        — response body status ≠ 200, or 5xx after retries exhausted
└── TecdocValidationError — Pydantic ValidationError on response parse (wraps __cause__)
```

**Retry policy**: `httpx.HTTPTransport(retries=3, backoff_factor=0.5)`. Only on 5xx. 4xx (except 429) never retried.

## Transport Layer Design

**Request construction** in `BaseService._request(operation, params)`:
1. Build body: `{operation: {**default_params, **params}}` with `to_camel()` on param keys
2. If param declares `wraps_integer_list`, wrap: `list[int]` → `{"array": [...]}`
3. POST to `{endpoint_url}/{operation}` with `X-API-Key` header
4. Inspect response: if `status != 200` → `TecdocAPIError`
5. Check HTTP status: 401/403 → `TecdocAuthError`
6. `normalize_envelope(json_data)` → `list[dict]`
7. Parse each dict into target Pydantic model (raises `TecdocValidationError` on failure)

**Envelope normalization algorithm**:
```
if "data" in response and isinstance(response["data"], dict) and "array" in response["data"]:
    return response["data"]["array"]  # Pattern A
else:
    # Pattern B: find first list-typed field
    for key, value in response.items():
        if isinstance(value, list):
            return value
    raise TecdocAPIError("Unrecognized response envelope")
```

## Threat Matrix

N/A — this is a pure HTTP client library. No shell commands, subprocesses, VCS/PR automation, executable-file classification, or process-integration boundaries are changed or introduced.

## Open Questions

None — all design decisions resolved.
