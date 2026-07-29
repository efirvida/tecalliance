# Proposal: Python Client for TecdocToCat Pegasus 3.0 JSON API

## Intent

Greenfield Python 3.14+ client for Tecalliance TecdocToCat JSON API (70+ automotive parts ops). Deliverable: scaffold, HTTP transport, Pydantic v2 models, ~12 essential operations.

## Scope

### In Scope
- `uv` project scaffold (`pyproject.toml`, httpx, pydantic v2, pytest, ruff, mypy)
- Core HTTP client: X-API-Key auth, retry+backoff, dual-envelope normalization
- Pydantic v2 models per domain: vehicle, article, reference-data, catalog
- Vehicle search: `getLinkageTargets` (12 target types), `getVehicleByIds3`, `getVehicleIdsByCriteria`
- Reference data: `getManufacturers`, `getModelSeries`, `getBrands`, `getLanguages`, `getCountries`, `getVersion`
- Tests for transport, envelope, model validation; README quickstart

### Out of Scope
- Article search, VIN decode, cross-reference — Phase 2
- Engine/Axle sub-catalogs — Phase 2
- Dynamic IP/key registration — Phase 3
- SOAP endpoint

## Capabilities

### New Capabilities
- `client-core`: httpx transport, X-API-Key auth, retry, envelope normalization, typed exceptions
- `pydantic-models`: per-domain Pydantic v2 models (`vehicle.py`, `article.py`, `reference.py`, `catalog.py`)
- `vehicle-search`: `getLinkageTargets`, `getVehicleByIds3`, `getVehicleIdsByCriteria`
- `reference-data`: `getManufacturers`, `getModelSeries`, `getBrands`, `getLanguages`, `getCountries`, `getVersion`
- `project-scaffold`: `uv init` + tooling, `src/tecdoc_client/` package layout

### Modified Capabilities
None — greenfield.

## Approach

`TecdocClient` composes domain services. Each method: typed params → JSON body → POST → typed Pydantic return. `utils.normalize_envelope()` detects legacy (`data.array`) vs modern (direct arrays) response patterns, normalizing to `list[T]`.

| Decision | Rationale |
|----------|-----------|
| `services/` (not `operations/`) | Agreed architecture; cleaner domain separation |
| Pydantic v2 (not dataclasses) | Validation + serialization + autocomplete for 70+ ops |
| httpx (sync+async) | Single dependency for both modes |
| `Optional[...]` everywhere | API XSD uses `minOccurs=0` for nearly every field |

## Affected Areas

| Area | Impact |
|------|--------|
| `src/tecdoc_client/` | New (~15 files) |
| `pyproject.toml` | New |
| `tests/` | New (httpx mocks) |
| `README.md` | New |

## Risks

| Risk | Likelihood | Mitigation |
|------|------------|------------|
| Unseen response shapes break envelope normalizer | Med | Log unknown patterns; add regression tests |
| Null fields cause Pydantic validation errors | Med | `Optional[...]` everywhere; `exclude_none=True` |
| 10K pagination limit surprises users | Low | Surface `maxAllowedPage`; document need for filters |

## Rollback Plan

Package-only rollback. Pin version, revert git tag. No infra/db.

## Dependencies

- Python 3.14+, uv, httpx ≥ 0.28, pydantic ≥ 2.10
- External: Tecalliance API key + endpoint URL (configured, not hardcoded)

## Success Criteria

- [ ] `uv sync` installs clean; `ruff check` + `mypy src/` pass at zero errors
- [ ] All ~12 MVP operations return typed Pydantic models
- [ ] Sync and async paths work with same service methods
- [ ] Tests cover envelope normalization, auth failure, model validation
- [ ] README has copy-pasteable quickstart example
