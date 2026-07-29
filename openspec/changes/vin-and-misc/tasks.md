# Tasks: VIN Decode, Autocomplete, LinkageTargetType Expansion, and CI/CD

## Review Workload Forecast

| Field | Value |
|-------|-------|
| Estimated changed lines | ~900–1100 (enum + 3 models + 2 services + 2 test files + 2 client wirings + CI + config) |
| 400-line budget risk | High |
| Chained PRs recommended | Yes |
| Suggested split | PR 1 Foundation → PR 2 VIN → PR 3 Autocomplete + CI |
| Delivery strategy | ask-on-risk |
| Chain strategy | stacked-to-main |

Decision needed before apply: Yes
Chained PRs recommended: Yes
Chain strategy: stacked-to-main
400-line budget risk: High

### Suggested Work Units

| Unit | Goal | PR | Focused test command | Runtime harness | Rollback boundary |
|------|------|----|----------------------|-----------------|-------------------|
| 1 | Enum + 3 models + tests | PR 1 | `uv run pytest tests/test_enums.py tests/test_models.py` | N/A — pure data | Revert `enums.py` + model adds; zero consumer risk |
| 2 | VIN svc (sync+async) + tests + wire | PR 2 | `uv run pytest tests/test_vin_service.py` | N/A — `pytest-httpx` mocks | Revert `vin_service.py` + `.vin`; models/enum untouched |
| 3 | Autocomplete svc + tests + CI | PR 3 | `uv run pytest tests/test_autocomplete_service.py` | Real GitHub Actions on push | Revert service + `.autocomplete` + `ci.yml`; enum/VIN untouched |

## Phase 1: Foundation — Enum + Models

- [x] 1.1 Add `HC="C"`, `BUS="B"`, `TRAILER="T"`, `HGV="H"` to `LinkageTargetType` in `src/tecdoc_client/enums.py`
- [x] 1.2 Add `VinDetails` to `src/tecdoc_client/models/vehicle.py` — Optional fields, `extra="allow"`, `populate_by_name=True`
- [x] 1.3 Add `VinPart` to `src/tecdoc_client/models/vehicle.py` — Optional fields, `extra="allow"`, `populate_by_name=True`
- [x] 1.4 Add `AutoCompleteSuggestion` to `src/tecdoc_client/models/vehicle.py` — Optional fields, `extra="allow"`
- [x] 1.5 Export the 3 new models in `src/tecdoc_client/models/__init__.py`
- [x] 1.6 Create `tests/test_enums.py`: assert 12 `LinkageTargetType` members, C/B/T/H present, wire values correct

## Phase 2: VIN Service (depends on Phase 1)

- [x] 2.1 Create `src/tecdoc_client/services/vin_service.py` with `VinService` (sync) + `AsyncVinService` (async)
- [x] 2.2 Sync `get_vehicle_data_by_vin_ext(vin, *, country, country_group_flag)` → POST `getVehicleDataByVINExt`, map → `list[VinVehicleData]`
- [x] 2.3 Sync `get_parts_by_vin_ext(vin, *, country, country_group_flag, assembly_group_filter)` → POST `getPartsByVINExt`, map → `list[VinPartData]`
- [x] 2.4 Async mirrors of both methods (`await self._request`, same signatures)
- [x] 2.5 Wire `VinService`/`AsyncVinService` into `TecdocClient`/`AsyncTecdocClient` in `client.py` as `.vin` property + close in `close()`/`aclose()`
- [x] 2.6 Create `tests/test_vin_service.py`: VIN round-trip, camelCase param mapping, empty response, auth error, async parity

## Phase 3: Autocomplete Service (depends on Phase 1)

- [x] 3.1 Create `src/tecdoc_client/services/autocomplete_service.py` with `AutoCompleteService` (sync) + `AsyncAutoCompleteService`
- [x] 3.2 Sync `get_autocomplete_suggestions(search_term, *, lang, max_results)` → POST `getAutoCompleteSuggestions`, map → `list[AutocompleteSuggestion]`
- [x] 3.3 Async mirror
- [x] 3.4 Wire into `client.py` as `.autocomplete` property + close in `close()`/`aclose()`
- [x] 3.5 Create `tests/test_autocomplete_service.py`: typeahead round-trip, `lang`/`maxResults` mapping, empty response, async parity

## Phase 4: CI/CD

- [x] 4.1 Create `.github/workflows/ci.yml` — trigger on `push` + `pull_request`, job: `uv sync` → `ruff check` → `mypy src/` → `pytest`
- [x] 4.2 Flip `openspec/config.yaml`: `testing.available: true` + `quality.{linter,type_checker}.available: true`
- [x] 4.3 First push: confirm CI green end-to-end
