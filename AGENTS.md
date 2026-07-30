# AGENTS.md — tecdoc-client

Python client for Tecalliance TecdocToCat Pegasus 3.0 JSON API.

## Quick reference

```bash
uv sync                  # install (also works for dev deps)
uv run pytest -v         # all tests
uv run pytest tests/test_{file}.py -v   # single file
uv run ruff check src/ tests/           # lint
uv run mypy src/                        # type check (strict)
uv run ruff format src/ tests/          # format
```

CI checks: `ruff check → mypy → pytest` — all via `uv run`. Run in that order for pre-commit.

## Architecture

```
src/tecdoc_client/
├── client.py              — TecdocClient + AsyncTecdocClient facades
├── services/
│   ├── base.py            — BaseService / AsyncBaseService (httpx transport, auth, retry, normalize)
│   ├── reference_service.py
│   ├── vehicle_service.py
│   ├── article_service.py
│   ├── catalog_service.py
│   ├── vin_service.py
│   ├── autocomplete_service.py
│   ├── axle_service.py
│   ├── motor_service.py
│   └── dynamic_service.py
├── models/                — Pydantic v2 models with camelCase→snake_case aliases
│   ├── reference.py
│   ├── vehicle.py
│   ├── article.py
│   └── catalog.py
├── enums.py               — API defaults + StrEnum/Eunm for filter params
├── exceptions.py          — TecdocError → TecdocAuthError, TecdocAPIError, etc.
└── utils.py               — normalize_response, build_array_param, split_batch
```

### Key patterns

- **Dual sync/async**: every service has a sync (`BaseService`) and async (`AsyncBaseService`) version. The facade (`TecdocClient` / `AsyncTecdocClient`) composes both.
- **Transport layer**: `BaseService._request("operationName", params)` POSTs `{operationName: merged_params}` to the endpoint. Returns normalized list of dicts. Use `_map_results(result, ModelClass)` to parse into Pydantic models. Use `_request_raw()` when you need the full response dict (e.g. pagination metadata).
- **API envelope normalization**: `utils.normalize_response()` handles two patterns — `{"data": {"array": [...]}}` (Pattern A, preferred) or first top-level list field (Pattern B, fallback). Always train new models against both.
- **Error semantics**: API always returns HTTP 200 with body-level `status`. `_handle_body_status()` routes 401/403 to `TecdocAuthError`, other non-200 to `TecdocAPIError`. HTTP-level 401/403 also raises `TecdocAuthError` with key prefix in message.
- **Retry**: `httpx.HTTPTransport(retries=max_retries)` — enabled by default (3 retries). Tests MUST pass `max_retries=0` so `pytest-httpx` can intercept.
- **Default params**: `provider=10`, `lang="en"`, `articleCountry="DE"`, `country="DE"` — injected into every request. Caller params override via `_build_params()`.

## Testing

- `pytest` with `asyncio_mode = "auto"`, `pytest-httpx` for HTTP mocking.
- Conftest provides `base_service_kwargs` fixture with `max_retries=0` (required for mock interception).
- Service fixtures (`ref_svc_kwargs`, `article_svc_kwargs`, etc.) compose from `base_service_kwargs`.
- Test classes group sync/async per operation: `TestGetManufacturers` + `TestAsyncGetManufacturers`.
- Async tests need `@pytest.mark.asyncio`.
- Model validation tests use plain dicts, no HTTP mocking needed.
- Ruf lint excludes `pytest`-friendly per-file ignores in `tests/*` (S101, SLF001, ANN001, etc.).

### Adding a new service

1. Create `services/{name}_service.py` with sync + async classes inheriting `BaseService` / `AsyncBaseService`.
2. Add Pydantic models in `models/{name}.py` or augment existing model files.
3. Wire into `client.py` (`TecdocClient` + `AsyncTecdocClient`).
4. Export new models from `models/__init__.py`.
5. Tests: mock via `pytest-httpx`, always pass `max_retries=0`.

## Style

- Ruff with `select = ["ALL"]`, line length 100, double quotes, `target-version = "py314"`.
- Mypy `--strict` on `src/`, excludes `tests/`.
- Python 3.14+ idioms. No type: ignore unless unavoidable.
- Pydantic v2: `model_config = ConfigDict(extra="allow")`, `AliasGenerator` for camelCase→snake_case aliasing.
- Helper functions (`_optional_int_param`, `_optional_str_param`, `_build_optional_params`) are module-private in each service file for building request params.

## SDD / OpenSpec

Change artifacts live in `openspec/changes/{change-name}/`. The repo is `engram`-backed for SDD context. `openspec/config.yaml` has testing/quality configuration for the SDD pipeline. New changes follow the SDD workflow (proposal → spec → design → tasks → apply → verify → archive).

## Build & package

- Build backend: `hatchling`. Package: `src/tecdoc_client`.
- Dependencies: `httpx>=0.28`, `pydantic>=2.10`.
- Dev: `pytest`, `pytest-cov`, `pytest-httpx`, `pytest-asyncio`, `ruff`, `mypy`.
- `uv.lock` exists locally but IS gitignored (`.gitignore` has `uv.lock`). CI runs `uv sync --frozen` which requires a lockfile — this may fail in CI unless `uv.lock` is tracked or the command changes to `uv sync` (without `--frozen`).
