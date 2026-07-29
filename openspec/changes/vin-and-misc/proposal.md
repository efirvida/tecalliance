# Proposal: VIN Decode, Autocomplete, LinkageTargetType Expansion, and CI/CD

## Intent

Extend the tecdoc-client with VIN-based vehicle identification and parts lookup, typeahead suggestions, full vehicle-type enumeration, and automated CI validation — all following established Phase 1/2 patterns.

## Scope

### In Scope
- VIN decode: `getVehicleDataByVINExt` (vehicle data from VIN), `getPartsByVINExt` (OE parts from VIN)
- Autocomplete: `getAutoCompleteSuggestions` (typeahead text suggestions)
- LinkageTargetType: add HC="C" (Heavy Commercial), BUS="B" (Bus), TRAILER="T" (Trailer), HGV="H" (Heavy Goods Vehicle)
- CI/CD: GitHub Actions workflow — ruff → mypy → pytest on push/PR

### Out of Scope
- VIN validation logic (library responsibility)
- Autocomplete caching or debouncing (front-end concern)
- Production CI beyond lint + type-check + test (no deploy/publish)

## Capabilities

### New Capabilities
- `vin-services`: VIN lookup — vehicle identification (`getVehicleDataByVINExt`) and OE parts (`getPartsByVINExt`), sync + async
- `autocomplete-service`: Typeahead suggestions via `getAutoCompleteSuggestions`, sync + async
- `ci-cd-pipeline`: GitHub Actions workflow validating ruff, mypy, and pytest on every push and PR

### Modified Capabilities
- `vehicle-search`: `LinkageTargetType` enum gains 4 values (HC, BUS, TRAILER, HGV)
- `client-core`: `TecdocClient` facade exposes `get_vehicle_data_by_vin`, `get_parts_by_vin`, `get_autocomplete_suggestions`
- `pydantic-models`: New VIN response models in `vehicle.py` + autocomplete suggestion model

## Approach

All new services mirror `vehicle_service.py` exactly: `sync_service._request(...)` / `async_service._request(...)` wrappers with keyword-only params, `_optional_*` helpers, `_map_results`, and Pydantic `**item` mapping. Enum expansion is additive-only — zero breaking changes.

CI uses `uv` for all tooling. Single workflow file: `uv run ruff check`, `uv run mypy src/`, `uv run pytest`.

## Affected Areas

| Area | Impact | Description |
|------|--------|-------------|
| `src/tecdoc_client/enums.py` | Modified | +4 LinkageTargetType members |
| `src/tecdoc_client/services/vin_service.py` | New | Sync + async: `get_vehicle_data_by_vin_ext`, `get_parts_by_vin_ext` |
| `src/tecdoc_client/services/autocomplete_service.py` | New | Sync + async: `get_autocomplete_suggestions` |
| `src/tecdoc_client/models/vehicle.py` | Modified | New VIN response models (`VinVehicleData`, `VinPartData`) |
| `src/tecdoc_client/models/__init__.py` | Modified | Export new models |
| `src/tecdoc_client/services/__init__.py` | Modified | Export new services |
| `src/tecdoc_client/__init__.py` | Modified | Wire new methods on `TecdocClient` / `AsyncTecdocClient` |
| `.github/workflows/ci.yml` | New | ruff → mypy → pytest |
| `tests/test_vin_service.py` | New | VIN endpoint tests |
| `tests/test_autocomplete_service.py` | New | Autocomplete endpoint tests |
| `tests/test_enums.py` | Modified | +4 enum value assertions |

## Risks

| Risk | Likelihood | Mitigation |
|------|------------|------------|
| VIN API response shape differs from vehicle-search patterns | Med | Model fields default `Optional`; `model_config = {"extra": "allow"}` until real payloads confirmed |
| CI fails first push due to new-service import errors | Low | Scaffold services + models before wiring exports; test incrementally |

## Rollback Plan

Remove `vin_service.py`, `autocomplete_service.py`, `.github/workflows/ci.yml`. Remove +4 enum members. Revert `__init__.py`, `services/__init__.py`, `models/__init__.py` exports.

## Dependencies

None — all patterns (`_request`, `_map_results`, `_optional_*`, dual sync/async) exist in codebase. No new packages.

## Success Criteria

- [ ] `getVehicleDataByVINExt` and `getPartsByVINExt` return typed models (sync + async)
- [ ] `getAutoCompleteSuggestions` returns typed suggestion list (sync + async)
- [ ] All 12 `LinkageTargetType` values present and tested
- [ ] CI workflow passes: ruff clean, mypy zero errors, all tests green
