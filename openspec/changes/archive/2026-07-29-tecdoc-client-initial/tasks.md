# Tasks: Python Client for TecdocToCat Pegasus 3.0 JSON API

## Review Workload Forecast

| Field | Value |
|-------|-------|
| Estimated changed lines | ~1810 (incl. tests, README) |
| 400-line budget risk | High |
| Chained PRs recommended | Yes |
| Delivery strategy | auto-chain |
| Chain strategy | stacked-to-main |
| Reviewer budget per PR | 600 (user-set) |

Decision needed before apply: No
Chained PRs recommended: Yes
Chain strategy: stacked-to-main
400-line budget risk: High

### Suggested Work Units

| Unit | Goal | Likely PR | Focused test command | Runtime harness | Rollback boundary |
|------|------|-----------|----------------------|-----------------|-------------------|
| 1 | Foundation: scaffold + transport + envelope + transport tests | PR 1 | `uv run pytest tests/test_transport.py` | `uv run python -c "import tecdoc_client"` | Revert scaffold + base; package never published |
| 2 | Reference data: models + service + client skeleton + tests | PR 2 | `uv run pytest tests/test_reference_service.py` | respx-mocked `get_manufacturers()` end-to-end | Revert reference service + models |
| 3 | Vehicle search: models + service + tests | PR 3 | `uv run pytest tests/test_vehicle_service.py` | respx-mocked `get_linkage_targets()` end-to-end | Revert vehicle service + models |
| 4 | MVP completion: article/catalog stubs + README + model tests | PR 4 | `uv run pytest` | `uv run python examples/full_demo.py` | Revert article/catalog stubs; docs revert only |

Per-PR line budgets: PR1 ≈ 560, PR2 ≈ 360, PR3 ≈ 440, PR4 ≈ 450. All under the 600-line cap.

---

## Phase 1: Foundation (PR 1 — ≈ 560 lines) ✅ COMPLETE 2026-07-29

### Task 1: Project scaffold
**Files**: `pyproject.toml`, `ruff.toml`, `mypy.ini`, `.gitignore`, `src/tecdoc_client/__init__.py`
**Complexity**: M
**Lines**: ~80
**Depends on**: —
**Acceptance**: `uv sync` clean; `uv run ruff check` exit 0; `uv run mypy src/tecdoc_client/` exit 0; `python -c "import tecdoc_client"` succeeds.
**Description**: `uv init` (lib mode), add deps (httpx≥0.28, pydantic≥2.10, pytest, pytest-cov, ruff, mypy, pytest-asyncio, respx), src layout, ruff+mypy config, git init.

### Task 2: Exception hierarchy
**Files**: `src/tecdoc_client/exceptions.py`
**Complexity**: S
**Lines**: ~30
**Depends on**: Task 1
**Acceptance**: All 4 classes importable; `except TecdocError` catches all subclasses; `TecdocValidationError.__cause__` chain works.
**Description**: `TecdocError` base + `TecdocAuthError` (401/403), `TecdocAPIError` (body status≠200 or 5xx exhausted), `TecdocValidationError` (wraps `pydantic.ValidationError`).

### Task 3: Enums & API constants
**Files**: `src/tecdoc_client/enums.py`
**Complexity**: S
**Lines**: ~40
**Depends on**: Task 1
**Acceptance**: `LinkageTargetType` has 12 values; `Provider` default; article include flags enum importable.
**Description**: `LinkageTargetType` (12 values: vehicles, engines, axles, cv, hcv, etc. from XSD), `Provider`, article include flags enum.

### Task 4: Envelope normalizer + utils
**Files**: `src/tecdoc_client/utils.py`
**Complexity**: M
**Lines**: ~50
**Depends on**: Task 2
**Acceptance**: `normalize_envelope()` extracts `data.array` (Pattern A) and finds first list field (Pattern B); unknown envelope raises `TecdocAPIError`; `to_camel` converts snake→camel; `wrap_integer_list()` wraps `list[int]`→`{"array": [...]}`.
**Description**: `normalize_envelope()` Pattern A/B detection, `to_camel()` helper, `wrap_integer_list()` for `integerList` wrapping.

### Task 5: Base HTTP service
**Files**: `src/tecdoc_client/services/base.py`, `src/tecdoc_client/services/__init__.py`
**Complexity**: L
**Lines**: ~180
**Depends on**: Tasks 2, 3, 4
**Acceptance**: Sync `_request` + async `_request_async` send POST with `X-API-Key`, retry on 5xx, raise correct exceptions, normalize envelope, parse Pydantic models, inject default params.
**Description**: `BaseService.__init__(api_key, endpoint_url, provider, lang, country, article_country, timeout, max_retries)`, sync + async `_request` with httpx built-in retry (backoff 0.5s, factor 2), X-API-Key header, body builder, status checks, error mapping.

### Task 6: Transport + envelope tests
**Files**: `tests/conftest.py`, `tests/test_transport.py`
**Complexity**: M
**Lines**: ~180
**Depends on**: Task 5
**Acceptance**: All 6 client-core scenarios pass: 401→`TecdocAuthError`, 500 retry-then-success, 500 retry-exhaustion, non-200 body, Pattern A & B normalize, Pydantic parse failure→`TecdocValidationError`.
**Description**: respx-mocked tests for 401→Auth, 5xx retry+exhaust, non-200 body status, both envelope patterns, success round-trip, validation failure.

---

## Phase 2: Reference Data (PR 2 — ≈ 360 lines) ✅ COMPLETE 2026-07-29

### Task 7: Reference models ✅
**Files**: `src/tecdoc_client/models/__init__.py`, `src/tecdoc_client/models/reference.py`
**Complexity**: M
**Lines**: ~100
**Depends on**: Task 4
**Acceptance**: 6 models parse camelCase JSON; `extra="allow"` preserves unknowns in `model_extra`; `model_dump(by_alias=True, exclude_none=True)` round-trips cleanly.
**Description**: `Manufacturer`, `ModelSeries`, `Brand`, `Language`, `Country`, `VersionInfo` — `populate_by_name=True`, `extra="allow"`, `Field(alias=...)` for all attrs.

### Task 8: Reference service ✅
**Files**: `src/tecdoc_client/services/reference_service.py`
**Complexity**: M
**Lines**: ~90
**Depends on**: Tasks 5, 7
**Acceptance**: All 6 ops return typed lists/models; default params injected; empty `data.array`→`[]` (not None); async counterpart works.
**Description**: `ReferenceService` + `AsyncReferenceService` with `get_manufacturers(modifier?, favored_list?)`, `get_model_series(manu_id)`, `get_brands`, `get_languages`, `get_countries`, `get_version`; default param injection from constructor.

### Task 9: Client facade (initial) ✅
**Files**: `src/tecdoc_client/client.py`, `src/tecdoc_client/__init__.py`
**Complexity**: M
**Lines**: ~60
**Depends on**: Task 8
**Acceptance**: `TecdocClient(api_key=..., endpoint_url=..., provider=10, lang="en", country="DE")` constructs; sync + async reference methods work.
**Description**: `TecdocClient` + `AsyncTecdocClient` facades; constructor takes 6 required params; delegates to `ReferenceService`; exports from `__init__.py` with `__version__`.

### Task 10: Reference service tests ✅
**Files**: `tests/test_reference_service.py`
**Complexity**: M
**Lines**: ~110
**Depends on**: Tasks 8, 9
**Acceptance**: All 6 ops tested with respx; default param injection verified; empty envelope→`[]`; `favored_list` flows into body.
**Description**: Test all 6 reference operations against respx mocks; assert default param injection; empty `data.array` returns `[]`; `favored_list` flows into request body.

---

## Phase 3: Vehicle Search (PR 3 — ≈ 440 lines) ✅ COMPLETE 2026-07-29

### Task 11: Vehicle models (incl. full LinkageTargetDetails) ✅
**Files**: `src/tecdoc_client/models/vehicle.py`
**Complexity**: L
**Lines**: ~200
**Depends on**: Task 7
**Acceptance**: `LinkageTargetDetails` has 40+ Optional fields covering all target types; camelCase alias round-trips; `extra="allow"` works.
**Description**: `VehicleSummary`, `VehicleDetail`, full `LinkageTargetDetails` (40+ Optional fields: common, vehicle/PC, engine, CV, axle per XSD lines 607-997).

### Task 12: Vehicle service ✅
**Files**: `src/tecdoc_client/services/vehicle_service.py`
**Complexity**: L
**Lines**: ~120
**Depends on**: Tasks 5, 11
**Acceptance**: All 3 ops work sync+async; `integerList` wrap transparent; `max_allowed_page` accessible; invalid enum→`ValueError` pre-HTTP.
**Description**: `VehicleService` + `AsyncVehicleService` with `get_linkage_targets(linkage_target_type, search_term, page, per_page)`, `get_vehicle_by_ids(car_ids)` (transparent `integerList` wrap), `get_vehicle_ids_by_criteria(manu_id, model_id, year_from, year_to, fuel_type, power_hp_from, power_hp_to, capacity_cc_from, capacity_cc_to)`.

### Task 13: Vehicle service tests ✅
**Files**: `tests/test_vehicle_service.py`
**Complexity**: M
**Lines**: ~120
**Depends on**: Task 12
**Acceptance**: All 6 vehicle-search scenarios pass; integerList wrap verified in body; pagination metadata surfaced; empty result; invalid enum rejected pre-HTTP.
**Description**: Test all 3 vehicle operations; assert `{"array": [...]}` wrap in body for carIds; `max_allowed_page` returned; empty result; invalid enum raises `ValueError` before HTTP.

---

## Phase 4: MVP Completion (PR 4 — ≈ 450 lines) ✅ COMPLETE 2026-07-29

### Task 14: Article + catalog model skeletons ✅
**Files**: `src/tecdoc_client/models/article.py`, `src/tecdoc_client/models/catalog.py`, `src/tecdoc_client/models/__init__.py`
**Complexity**: M
**Lines**: ~110
**Depends on**: Task 7
**Acceptance**: Skeletons importable; nested types are separate models; docstrings note Phase 2 will add full field coverage.
**Description**: `ArticleSummary`, `ArticleRecord`, `ArticlePrice` models; `AssemblyGroupNode`, `ShortCut`, `GenericArticle` models; `__init__.py` exports updated.

### Task 15: Article + catalog service stubs ✅
**Files**: `src/tecdoc_client/services/article_service.py`, `src/tecdoc_client/services/catalog_service.py`, `src/tecdoc_client/services/base.py`
**Complexity**: S
**Lines**: ~130
**Depends on**: Tasks 12, 14
**Acceptance**: Classes exist and are importable; `search_articles()` and `get_assembly_group_tree()` are functional with real API calls (not `NotImplementedError`).
**Description**: `ArticleService` / `AsyncArticleService` with `search_articles()`; `CatalogService` / `AsyncCatalogService` with `get_assembly_group_tree()`; added `_map_results()` helper to `BaseService` / `AsyncBaseService`.

### Task 16: Client facade completion ✅
**Files**: `src/tecdoc_client/client.py`
**Complexity**: S
**Lines**: ~90
**Depends on**: Tasks 12, 15
**Acceptance**: `client.vehicles`, `client.articles`, `client.catalog` accessible on both sync+async; `client.reference` still works.
**Description**: Added `.articles` and `.catalog` properties on both `TecdocClient` and `AsyncTecdocClient`; `aclose()` properly closes all 4 services.

### Task 17: Model validation tests ✅
**Files**: `tests/test_models.py`
**Complexity**: M
**Lines**: ~340
**Depends on**: Tasks 11, 14
**Acceptance**: All 5 pydantic-models scenarios pass: alias mapping, `exclude_none` round-trip, `extra="allow"` preserves unknowns, nested record parsing, `LinkageTargetDetails` field coverage.
**Description**: 30 tests covering all model families: alias mapping camelCase→snake_case, `model_dump(by_alias=True, exclude_none=True)`, `extra="allow"` preserves unknown fields, serialization round-trip.

### Task 18: README ✅
**Files**: `README.md`
**Complexity**: M
**Lines**: ~160
**Depends on**: Tasks 1, 9, 16
**Acceptance**: Contains install, sync quickstart, async quickstart, API key setup (`TECDOC_API_KEY`), supported operations table, links to OpenSpec.
**Description**: Complete README with installation, sync+async quickstart, configuration table, operation matrix, development setup, project status roadmap, architecture diagram.

### Task 19: Final verification gate ✅
**Files**: (no new files)
**Complexity**: S
**Lines**: ~0
**Depends on**: All previous
**Acceptance**: `uv run ruff check` + `uv run mypy src/tecdoc_client/` + `uv run pytest` all green; all tasks `[x]`.
**Description**: ✅ ruff check: all checks passed. ✅ mypy src/: success, no issues. ✅ pytest -v: 128 passed. ✅ import test: OK.

---

## Implementation Order & Dependency Graph

```
Task 1 (scaffold)
   ├── Task 2 (exceptions) ─┐
   ├── Task 3 (enums)      ─┼──► Task 4 (utils) ──► Task 5 (base service) ──► Task 6 (transport tests)        [PR 1]
   └────────────────────────┘                          │
                                                      ▼
                          Task 7 (reference models) ──► Task 8 (reference service) ──► Task 9 (client init)    [PR 2]
                                                                                      │
                                                      ┌───────────────────────────────┘
                                                      ▼
                                          Task 11 (vehicle models) ──► Task 12 (vehicle service) ──► Task 13 (vehicle tests)  [PR 3]
                                                                                                        │
                                                                                ┌───────────────────────┘
                                                                                ▼
   Task 14 (article/catalog models) ──► Task 15 (article/catalog stubs) ──► Task 16 (client complete) ──► Task 17 (model tests) ──► Task 18 (README) ──► Task 19 (verify)  [PR 4]
```

## Notes

- `tdd: false` in `openspec/config.yaml` → tests written alongside production code (each test task follows its production task in the same PR).
- Threat matrix from design marked `N/A` (pure HTTP client library) — no explicit RED-test tasks required.
- Article and catalog models/services are intentionally **skeletons** in PR 4; full Phase 2 coverage deferred.
- `decision needed before apply: No` because delivery strategy is `auto-chain` — orchestrator proceeds with PR 1 immediately.
