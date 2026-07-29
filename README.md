# tecdoc-client

[![Python](https://img.shields.io/badge/Python-3.14+-blue.svg)](https://python.org)
[![Ruff](https://img.shields.io/badge/lint-ruff-261230?logo=ruff)](https://github.com/astral-sh/ruff)
[![Mypy](https://img.shields.io/badge/type-mypy-blue?logo=python)](https://mypy-lang.org/)

Python client for the Tecalliance TecdocToCat Pegasus 3.0 JSON API. Provides typed, validated access to 70+ automotive parts operations.

> 🚧 **Early development** — this package is under active construction.

## Features

- **Reference data**: manufacturers, model series, brands, languages, countries, API version
- **Vehicle search**: linkage targets (PC, LCV, CV, axles, engines, etc.), by criteria, by IDs
- **Article search**: direct article lookup by number (stub — Phase 2 expands this)
- **Catalog navigation**: assembly group tree for vehicle hierarchies (stub — Phase 2 expands this)
- **Sync + Async**: same API on both `TecdocClient` and `AsyncTecdocClient`
- **Pydantic v2 models**: `camelCase` ↔ `snake_case` mapping, `Optional` fields, `extra="allow"`
- **Error handling**: typed exception hierarchy (`TecdocError` → `TecdocAuthError`, `TecdocAPIError`, `TecdocValidationError`)
- **Retry with backoff**: automatic retry on 5xx, configurable

## Installation

```bash
# Using uv (recommended)
uv add tecdoc-client

# Using pip
pip install tecdoc-client

# Development install
git clone <repo-url>
cd tecdoc-client
uv sync
```

## Quickstart

### Synchronous usage

```python
import os
from tecdoc_client import TecdocClient

client = TecdocClient(
    api_key=os.environ["TECDOC_API_KEY"],
)

# Get API data version
version = client.reference.get_version()
print(f"Supplier data: {version.version} (build {version.build_date})")

# Fetch manufacturers
manufacturers = client.reference.get_manufacturers()
for m in manufacturers[:5]:
    print(f"  {m.manu_name} (ID: {m.manu_id})")

# Search vehicles by criteria
bmw_series = client.vehicles.get_linkage_targets(
    manu_id=14,  # BMW
)
print(f"Found {len(bmw_series)} BMW targets")

# Get assembly group tree for a vehicle
tree = client.catalog.get_assembly_group_tree(
    linking_target_id=bmw_series[0].car_id,
)
print(f"Assembly groups: {len(tree)} nodes")

client.close()
```

### Asynchronous usage

```python
import asyncio
import os
from tecdoc_client import AsyncTecdocClient


async def main() -> None:
    async with AsyncTecdocClient(
        api_key=os.environ["TECDOC_API_KEY"],
    ) as client:
        version = await client.reference.get_version()
        print(f"Version: {version.version}")

        manufacturers = await client.reference.get_manufacturers()
        print(f"Manufacturers: {len(manufacturers)}")

asyncio.run(main())
```

### Full demo walkthrough

Run `uv run python examples/full_demo.py` for an end-to-end example that:
1. Creates a client with your API key
2. Fetches API version and manufacturers
3. Searches vehicles (BMW) and gets details
4. Crawls the assembly group tree for the first result

## Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `api_key` | `str` | *(required)* | Tecalliance API key |
| `endpoint_url` | `str` | Pegasus 3.0 JSON endpoint | Base URL for API operations |
| `provider` | `int` | `10` | Data provider ID |
| `lang` | `str` | `"en"` | Response language code |
| `article_country` | `str` | `"DE"` | Country for article data |
| `country` | `str` | `"DE"` | Country for vehicle/reference data |
| `timeout` | `float` | `30.0` | Request timeout in seconds |

Set your API key via environment variable:

```bash
export TECDOC_API_KEY="your-key-here"
```

## Supported Operations

| Domain | Operation | Method | Status |
|--------|-----------|--------|--------|
| Reference | `getManufacturers` | `reference.get_manufacturers()` | ✅ |
| Reference | `getModelSeries` | `reference.get_model_series(manu_id)` | ✅ |
| Reference | `getBrands` | `reference.get_brands()` | ✅ |
| Reference | `getLanguages` | `reference.get_languages()` | ✅ |
| Reference | `getCountries` | `reference.get_countries()` | ✅ |
| Reference | `getVersion` | `reference.get_version()` | ✅ |
| Vehicle | `getLinkageTargets` | `vehicles.get_linkage_targets()` | ✅ |
| Vehicle | `getVehicleIdsByCriteria` | `vehicles.get_vehicle_ids_by_criteria()` | ✅ |
| Vehicle | `getVehicleByIds3` | `vehicles.get_vehicle_by_ids(car_ids)` | ✅ |
| Article | `getArticleDirectSearchAllNumbersWithState` | `articles.search_articles(number)` | 🚧 |
| Catalog | `getChildNodesAllLinkingTarget2` | `catalog.get_assembly_group_tree(id)` | 🚧 |

✅ = Full implementation  
🚧 = Stub (Phase 2 expands)

## Development

```bash
# Install dev dependencies
uv sync

# Run tests
uv run pytest -v

# Lint
uv run ruff check src/ tests/

# Type check
uv run mypy src/

# Format code
uv run ruff format src/ tests/
```

## Project Status

- ✅ Phase 1 (PR 1): Transport layer, envelope normalization, error handling
- ✅ Phase 2 (PR 2): Reference data models and service
- ✅ Phase 3 (PR 3): Vehicle search models and service
- ✅ Phase 4 (PR 4): Article/catalog stubs, model tests, README
- 🔲 Phase 5: Article + catalog full implementation
- 🔲 Phase 6: VIN decode, cross-reference, pagination

## Architecture

See [openspec/changes/tecdoc-client-initial/design.md](openspec/changes/tecdoc-client-initial/design.md) for the full architecture document.

```
TecdocClient (facade)
 ├── ReferenceService  → getManufacturers, getModelSeries, getBrands, ...
 ├── VehicleService    → getLinkageTargets, getVehicleByIds, ...
 ├── ArticleService    → searchArticles
 └── CatalogService    → getChildNodesAllLinkingTarget2
       │
       └── BaseService (httpx transport, X-API-Key, retry, envelope normalize)
```

## License

MIT — see [LICENSE](LICENSE) file.
