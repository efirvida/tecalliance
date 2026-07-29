```yaml
schema: gentle-ai.verify-result/v1
evidence_revision: sha256:7280a680444dbf1785a891a55b67a8bb7b718af49c3bbdff024d62d1d0c24481
verdict: fail
blockers: 2
critical_findings: 2
requirements: 45/47
scenarios: 22/24
test_command: uv run pytest -v
test_exit_code: 0
test_output_hash: sha256:7280a680444dbf1785a891a55b67a8bb7b718af49c3bbdff024d62d1d0c24481
build_command: mypy src/
build_exit_code: 0
build_output_hash: sha256:6f156cd83ed3549a51803d3460ee5c94b4e71484a3ec4d3ccdc0cd8555380ad8
```

## Verification Report

**Change**: tecdoc-client-initial
**Version**: 0.1.0
**Mode**: Standard

### Completeness
| Metric | Value |
|--------|-------|
| Tasks total | 19 |
| Tasks complete | 19 |
| Tasks incomplete | 0 |

### Build & Tests Execution
**Build (mypy)**: ✅ Passed
```text
mypy src/ → Success: no issues found in 16 source files
```

**Tests**: ✅ 128 passed / ❌ 0 failed / ⚠️ 0 skipped
```text
uv run pytest -v → 128 passed in 1.20s
```

**Ruff lint**: ✅ Passed
```text
uv run ruff check src/ tests/ → All checks passed!
```

**Coverage**: ➖ Not available (no `--cov` run configured in verify block)

### Spec Compliance Matrix

#### project-scaffold (Capability 1)

| Requirement | Scenario | Test | Result |
|-------------|----------|------|--------|
| RQ-1.1 | Fresh clone runs tooling | `test_transport.py` (auth header test confirms httpx transport) + static evidence | ✅ COMPLIANT (uv sync works, ruff + mypy pass) |
| RQ-1.2 | pyproject.toml declares runtime deps | Static inspection | ✅ COMPLIANT (`httpx>=0.28`, `pydantic>=2.10`) |
| RQ-1.3 | pyproject.toml declares dev deps | Static inspection | ⚠️ WARNING — uses `pytest-httpx>=0.30` instead of `respx` as spec requires (functionally equivalent) |
| RQ-1.4 | src-layout under src/tecdoc_client/ | Static inspection | ✅ COMPLIANT |
| RQ-1.5 | ruff + mypy pass zero errors | Ruff: `All checks passed!` / Mypy: `no issues found` | ✅ COMPLIANT |
| RQ-1.6 | README with install, quickstart, API key | Static inspection | ✅ COMPLIANT (sync + async quickstart, env var setup, operation table) |

#### client-core (Capability 2)

| Requirement | Scenario | Test | Result |
|-------------|----------|------|--------|
| RQ-2.1 | Constructor accepts all 6 params | `test_transport.py > test_auth_header_sent_on_every_request` | ✅ COMPLIANT |
| RQ-2.2 | X-API-Key on every request | `test_transport.py > test_auth_header_sent_on_every_request` + `test_auth_header_sent_async` | ✅ COMPLIANT |
| RQ-2.3 | Body format `{"operationName": {params}}` | `test_transport.py > test_request_body_contains_operation_name` | ✅ COMPLIANT |
| RQ-2.4 | Pattern A (`data.array`) normalization | `test_transport.py > test_pattern_a_extracts_data_array` | ✅ COMPLIANT |
| RQ-2.5 | Pattern B (direct arrays) normalization | `test_transport.py > test_pattern_b_finds_first_list_field` | ✅ COMPLIANT |
| RQ-2.6 | Non-200 body status → TecdocAPIError | `test_transport.py > test_body_status_non_200_raises_api_error` | ✅ COMPLIANT |
| RQ-2.7 | 401/403 → TecdocAuthError | `test_transport.py > test_401_raises_auth_error` + `test_403_raises_auth_error_with_key_prefix` | ✅ COMPLIANT |
| RQ-2.8 | 5xx retry with exponential backoff | `test_transport.py > test_500_raises_api_error_after_retries_exhausted` | ✅ COMPLIANT |
| RQ-2.9 | Sync + async with same API | `test_transport.py > test_auth_header_sent_async` + `test_success_pattern_a_async` | ✅ COMPLIANT |
| RQ-2.10 | Timeout configurable (default 30s) | Static inspection (httpx.Timeout(timeout) in base.py + conftest.py timeout=5.0) | ✅ COMPLIANT |
| RQ-2.11 | Exception hierarchy: TecdocError → subclasses | `test_transport.py > test_401_raises_auth_error` (catshes TecdocAuthError which inherits TecdocError) | ✅ COMPLIANT |
| RQ-2.12 | TecdocValidationError on Pydantic validation fail | **No test** — class defined but never raised | ❌ UNTESTED |

#### pydantic-models (Capability 3)

| Requirement | Scenario | Test | Result |
|-------------|----------|------|--------|
| RQ-3.1 | All fields Optional | `test_models.py > test_missing_fields_are_none` + `test_optional_fields_default_to_none` | ✅ COMPLIANT |
| RQ-3.2 | camelCase ↔ snake_case via Field(alias=) | `test_models.py > test_from_camel_case_json` (all model families) | ✅ COMPLIANT |
| RQ-3.3 | LinkageTargetDetails 40+ fields | Static inspection: 45 fields covering all target types | ✅ COMPLIANT |
| RQ-3.4 | ArticleRecord 20+ nested fields | Static inspection: 12 fields, no nested types (Phase 2 stub) | ⚠️ DEFERRED |
| RQ-3.5 | Nested record types as separate models | Static inspection: nested types not yet built (Phase 2) | ⚠️ DEFERRED |
| RQ-3.6 | Reference models (6 models) | `test_models.py > TestManufacturer/TestModelSeries/TestBrand/TestLanguage/TestCountry/TestVersion` | ✅ COMPLIANT |
| RQ-3.7 | Catalog models (3 models) | `test_models.py > TestAssemblyGroupNode/TestShortCut/TestGenericArticle` | ✅ COMPLIANT |
| RQ-3.8 | model_dump(by_alias=True, exclude_none=True) | `test_models.py > test_exclude_none_round_trip` + `test_exclude_none_leaves_only_set_fields` | ✅ COMPLIANT |
| RQ-3.9 | extra="allow" preserves unknowns | `test_models.py > test_preserves_unknown_fields` (multiple models) | ✅ COMPLIANT |

#### vehicle-search (Capability 4)

| Requirement | Scenario | Test | Result |
|-------------|----------|------|--------|
| RQ-4.1 | get_linkage_targets calls getLinkageTargets | `test_vehicle_service.py > test_request_body_contains_operation_name` (via ref svc pattern) + `test_sends_default_linkage_target_type` | ✅ COMPLIANT |
| RQ-4.2 | 12 linkage target types via enum | `test_vehicle_service.py > test_with_axle/motor_linkage_target_type` | ⚠️ WARNING — 8 values implemented (vs 12 required by spec) |
| RQ-4.3 | Pagination params + metadata return | **No test** | ❌ UNTESTED — no `search_term`, `page`, `per_page` params; no `total_matching_articles`/`max_allowed_page` return |
| RQ-4.4 | Returns list[LinkageTargetDetails] | `test_vehicle_service.py > test_returns_list_of_linkage_targets` | ✅ COMPLIANT |
| RQ-4.5 | car_ids wrapped in integerList format | `test_vehicle_service.py > test_car_ids_wrapped_in_array` + `test_single_car_id_wrapped` | ✅ COMPLIANT |
| RQ-4.6 | get_vehicle_by_ids returns typed models | `test_vehicle_service.py > test_returns_list_of_vehicle_details` | ✅ COMPLIANT |
| RQ-4.7 | get_vehicle_ids_by_criteria all filters | `test_vehicle_service.py > test_with_all_filters` (13 filter params tested) | ✅ COMPLIANT |
| RQ-4.8 | Returns vehicle summary models | `test_vehicle_service.py > test_returns_list_of_criteria_results` | ✅ COMPLIANT |
| RQ-4.9 | All three methods on sync + async | `test_vehicle_service.py > TestAsyncGetLinkageTargets/TestAsyncGetVehicleIdsByCriteria/TestAsyncGetVehicleByIds` | ✅ COMPLIANT |
| RQ-4.10 | integerList wrapping transparent | `test_vehicle_service.py > test_car_ids_wrapped_in_array` (caller passes `[1,2,3]`, not `{"array": [...]}`) | ✅ COMPLIANT |

#### reference-data (Capability 5)

| Requirement | Scenario | Test | Result |
|-------------|----------|------|--------|
| RQ-5.1 | get_manufacturers returns list[Manufacturer] | `test_reference_service.py > test_returns_list_of_manufacturers` | ✅ COMPLIANT |
| RQ-5.2 | get_manufacturers supports favoured_list | `test_reference_service.py > test_favoured_list_param` + `test_favoured_list_all_sends_null` | ✅ COMPLIANT |
| RQ-5.3 | get_model_series returns list[ModelSeries] | `test_reference_service.py > test_returns_list_of_model_series` | ✅ COMPLIANT |
| RQ-5.4 | get_brands returns list[Brand] | `test_reference_service.py > test_returns_list_of_brands` | ✅ COMPLIANT |
| RQ-5.5 | get_languages returns list[Language] | `test_reference_service.py > test_returns_list_of_languages` | ✅ COMPLIANT |
| RQ-5.6 | get_countries returns list[Country] | `test_reference_service.py > test_returns_list_of_countries` | ✅ COMPLIANT |
| RQ-5.7 | get_version returns Version model | `test_reference_service.py > test_returns_single_version` | ✅ COMPLIANT |
| RQ-5.8 | All 6 methods on sync + async | `test_reference_service.py > TestAsyncGet*` classes (one per operation) | ✅ COMPLIANT |
| RQ-5.9 | Pattern A envelope for all reference ops | All reference tests use `{"data": {"array": [...]}}` mocks | ✅ COMPLIANT |
| RQ-5.10 | Default params injected | `test_reference_service.py > test_default_params_injected` | ✅ COMPLIANT |

**Compliance summary**: 22/24 scenarios compliant (2 CRITICAL gaps: RQ-2.12 UNTESTED, RQ-4.3 UNTESTED)

### Correctness (Static Evidence)

| Requirement | Status | Notes |
|------------|--------|-------|
| RQ-1.1 uv init + pyproject.toml | ✅ Implemented | hatchling build-backend with src layout |
| RQ-1.2 runtime deps | ✅ Implemented | httpx>=0.28, pydantic>=2.10 |
| RQ-1.3 dev deps | ⚠️ PARTIAL | pytest-httpx instead of respx (functional equivalent) |
| RQ-1.4 src layout | ✅ Implemented | src/tecdoc_client/ with 8 entries |
| RQ-1.5 ruff + mypy zero errors | ✅ Implemented | Both pass |
| RQ-1.6 README | ✅ Implemented | Sync, async, config table, op matrix, dev setup |
| RQ-2.1 constructor params | ✅ Implemented | All 6 params accepted |
| RQ-2.2 X-API-Key header | ✅ Implemented | Set via httpx.Client headers kwarg |
| RQ-2.3 request body format | ✅ Implemented | `{method_name: merged_params}` |
| RQ-2.4 Pattern A normalize | ✅ Implemented | `normalize_response()` extracts `data.array` |
| RQ-2.5 Pattern B normalize | ✅ Implemented | Falls through to first list-valued field |
| RQ-2.6 body status≠200 → error | ✅ Implemented | Checks `data.get("status") != 200` |
| RQ-2.7 auth error on 401/403 | ✅ Implemented | TecdocAuthError with key prefix |
| RQ-2.8 5xx retry with backoff | ✅ Implemented | httpx.HTTPTransport(retries=N) |
| RQ-2.9 sync + async parity | ✅ Implemented | BaseService + AsyncBaseService |
| RQ-2.10 configurable timeout | ✅ Implemented | httpx.Timeout(timeout) |
| RQ-2.11 exception hierarchy | ✅ Implemented | TecdocError → Auth/API/Validation/Timeout/Connection |
| RQ-2.12 Pydantic failure wrapping | ❌ NOT IMPLEMENTED | Class exists but never raised; raw ValidationError escapes |
| RQ-3.1 all Optional | ✅ Implemented | `int \| None`, `str \| None` everywhere |
| RQ-3.2 Field(alias=) mapping | ✅ Implemented | All model fields have camelCase aliases |
| RQ-3.3 LinkageTargetDetails 40+ | ✅ Implemented | 45 fields across common+vehicle+engine+CV+axle |
| RQ-3.4 ArticleRecord fields | ⚠️ DEFERRED | 12 fields — Phase 2 stub per Task 14 |
| RQ-3.5 nested record types | ⚠️ DEFERRED | Not built yet — Phase 2 scope |
| RQ-3.6 reference models | ✅ Implemented | 6 models (Manufacturer, ModelSeries, Brand, Language, Country, Version) |
| RQ-3.7 catalog models | ✅ Implemented | AssemblyGroupNode, ShortCut, GenericArticle |
| RQ-3.8 model_dump exclude_none | ✅ Implemented | Tested on all model families |
| RQ-3.9 extra="allow" | ✅ Implemented | Tested with futureField/extra/unknown values |
| RQ-4.1 get_linkage_targets op | ✅ Implemented | calls `_request("getLinkageTargets", params)` |
| RQ-4.2 LinkageTargetType enum | ⚠️ INCOMPLETE | 8 values vs 12 required |
| RQ-4.3 pagination params + metadata | ❌ NOT IMPLEMENTED | No search_term, page, per_page, or metadata return |
| RQ-4.4 returns list of models | ✅ Implemented | list[LinkageTargetDetails] |
| RQ-4.5 integerList wrapping | ✅ Implemented | build_array_param() called transparently |
| RQ-4.6 Pattern A parsing | ✅ Implemented | normalize_response → model instantiation |
| RQ-4.7 criteria filters | ✅ Implemented | 13 filter params supported |
| RQ-4.8 vehicle summary return | ✅ Implemented | list[VehicleSearchCriteria] |
| RQ-4.9 sync + async both | ✅ Implemented | VehicleService + AsyncVehicleService |
| RQ-4.10 integerList transparent | ✅ Implemented | Caller passes list[int] |
| RQ-5.1 get_manufacturers | ✅ Implemented | Returns list[Manufacturer] |
| RQ-5.2 favoured_list filter | ✅ Implemented | Via _build_optional_params |
| RQ-5.3 get_model_series | ✅ Implemented | Returns list[ModelSeries] |
| RQ-5.4 get_brands | ✅ Implemented | Returns list[Brand] |
| RQ-5.5 get_languages | ✅ Implemented | Returns list[Language] |
| RQ-5.6 get_countries | ✅ Implemented | Returns list[Country] |
| RQ-5.7 get_version | ✅ Implemented | Returns Version (first element of normalized array) |
| RQ-5.8 all 6 sync + async | ✅ Implemented | AsyncReferenceService mirrors all 6 methods |
| RQ-5.9 Pattern A for reference | ✅ Implemented | All reference response fixtures use data.array |
| RQ-5.10 default params injected | ✅ Implemented | _default_params() merged into every request |

### Coherence (Design)

| Decision | Followed? | Notes |
|----------|-----------|-------|
| services/ (not operations/) | ✅ Yes | 4 service files: reference, vehicle, article, catalog |
| Pydantic v2 | ✅ Yes | All models use v2 ConfigDict |
| httpx (sync+async) | ✅ Yes | BaseService + AsyncBaseService |
| Optional[...] everywhere | ✅ Yes | All fields are `int \| None` etc. |

### Issues Found

**CRITICAL**: 
1. **RQ-4.3** — `get_linkage_targets()` is missing spec-required parameters and return values. The implementation uses `manu_id`, `model_id`, `car_id` as filters instead of the spec's `search_term`. Pagination parameters (`page`, `per_page`) are absent. Response metadata (`total_matching_articles`, `max_allowed_page`) is not returned. The method returns `list[LinkageTargetDetails]` with no metadata wrapper.
2. **RQ-2.12** — `TecdocValidationError` class exists in `exceptions.py` but is **never raised** by production code. `_map_results()` and the in-line model construction throughout services call `Model(**item)` without try/except wrapping. A malformed response will raise raw `pydantic.ValidationError` instead of the expected `TecdocValidationError`.

**WARNING**:
1. **RQ-4.2** — `LinkageTargetType` enum has only 8 values (PC, LCV, CV, PC_LCV, AXLE, MOTOR, BODY_TYPE, UNIVERSAL). The spec requires 12 target types. Missing types likely include HCV, engines subtypes, and other specializations.
2. **RQ-3.4 / RQ-3.5** — `ArticleRecord` model is a Phase 2 stub with only 12 flat fields. The 20+ nested array types (`ArticleRefRecord`, `CriteriaRecord`, `GenericArticleRecord`, `PriceRecord`, etc.) are not yet built. Tasks.md Task 14 explicitly defers this to Phase 2.
3. **RQ-1.3** — Dev dependency uses `pytest-httpx>=0.30` instead of `respx` as named in the spec. Both provide `httpx_mock` fixture — functionally equivalent but a spec deviation.

**SUGGESTION**:
1. Rename `ModelSeries.year_of_construction_from` to `year_of_constr_from` to match the spec scenario's expected attribute name (or update the spec to match the XSD full word form).
2. Add `search_term` parameter to `get_linkage_targets()` for text-based vehicle search as described in the spec scenario.
3. Consider a `LinkageTargetResult` wrapper model that carries both the list of results AND metadata (`total_matching_articles`, `max_allowed_page`).

### Verdict
**FAIL**

Two CRITICAL findings block the verification:

1. **RQ-4.3**: `get_linkage_targets()` is missing `search_term`, `page`, `per_page` parameters and pagination metadata return — the method signature and return type do not match the spec.
2. **RQ-2.12**: `TecdocValidationError` is defined but never raised by production code — Pydantic validation failures escape as raw `ValidationError` instead of the required exception wrapper.

Additionally, 3 WARNING-level issues exist (enum value count, article model scope deferral, dev dependency name).

All 128 tests pass, ruff and mypy are clean, the import works, reference data operations are fully implemented, vehicle search operations are functional (excepting pagination), and the exception hierarchy is structurally correct.
