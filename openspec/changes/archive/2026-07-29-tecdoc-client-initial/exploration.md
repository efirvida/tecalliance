# Exploration: TecdocToCat Pegasus 3.0 JSON API

## Executive Summary

The TecdocToCat Pegasus 3.0 API is a massive automotive parts catalog web service with **70 operations** exposed via SOAP and JSON. This exploration targets the **JSON endpoint** for a new Python client project (`tecdoc-client-initial`). The API covers the full lifecycle of automotive aftermarket parts lookup: vehicle identification (VIN, criteria, KType), article search (by number, OE cross-reference, trade numbers), catalog browsing (assembly groups, generic articles, brands), and reference data (languages, countries, key tables).

**Key architectural finding**: The API has two distinct response envelope patterns, a modern `getArticles` endpoint with 40+ include flags, deeply versioned operations (v2 through v7), and a unified `getLinkageTargets` search that covers 12 different linkage target types (vehicles, engines, axles, CVs, etc.).

---

## API Operation Groups

All 70 operations extracted from the XSD (lines 3-142), grouped by domain:

### 1. Vehicle Search & Identification (12 ops)

These are the entry points for finding vehicles in the TecDoc database:

| Operation | Description | Paged |
|-----------|-------------|-------|
| `getVehiclesByVIN` | Decode VIN to find vehicles (country, manuId, modelId filters) | No |
| `getVehicleDataByVINExt` | External VIN decode — returns raw string response | No |
| `getPartsByVINExt` | External parts by VIN — returns raw string response | No |
| `getLinkageTargets` | **Universal vehicle/engine/axle search** — 12 linkage target types, text search, facets | Yes |
| `getVehicleIdsByCriteria` | Filter vehicles by manufacturer, model, year, fuel, power, capacity, tonnage | No |
| `getVehicleIdsByKTypeNumber` | German KBA KType number lookup | No |
| `getVehicleIdsByKeyNumberPlates3` | License plate (Kennzeichen) → vehicles (newer API) | No |
| `getVehiclesByKeyNumberPlates` | License plate → vehicles (legacy) | No |
| `getVehicleIdsByMotor2` | Engine search → vehicles | No |
| `getVehicleIdsByMark` | Mark/brand → vehicles | No |
| `getVehicleIdsByVendorId2` | Vendor ID → vehicles | No |
| `getVehicleByIds3` / `getVehicleByIds4` | Vehicle details by ID (v3 includes axles, cabs, KBA, motors; v4 likely richer) | No |

**MVP picks**: `getVehiclesByVIN`, `getLinkageTargets`, `getVehicleByIds3`

### 2. Article Search & Lookup (16 ops)

Finding parts — the core business value:

| Operation | Description | Paged |
|-----------|-------------|-------|
| `getArticles` | **Flagship article search** — 40+ include flags, text search, linkage filters, date ranges, facets | Yes |
| `getArticleDirectSearchAllNumbersWithState` | Cross-reference search by any number type (OE, trade, EAN, etc.) | No |
| `getArticleIdsWithState` | Get article IDs matching criteria with state info | No |
| `getAssignedArticlesByIds4` | Vehicle-linked (assigned) articles by article IDs | No |
| `getAssignedArticlesByIds6` / `v7` | Assigned articles — newer versions | No |
| `getDirectArticlesByIds4` | Direct (non-linked) articles by IDs | No |
| `getDirectArticlesByIds6` / `v7` | Direct articles — newer versions | No |
| `getOEArticlesByVIN` | OE (original equipment) parts by VIN with aftermarket cross-ref | Yes |
| `getGenericArticles` | List all generic article categories (brake pads, oil filters, etc.) | No |
| `getGenericArticlesByManufacturer6` / `v7` | Generic articles for a manufacturer | No |
| `getArticleAccessoryList4` | Accessory parts for an article | No |
| `getArticlePartList` | Parts list (kit components) for an article | No |
| `getLinkedArticles` | Articles linked to a vehicle/engine/axle target | No |
| `getArticleLinkedAllLinkingTarget3` / `v4` | All linkage targets linked to an article | No |
| `getArticleLinkedAllLinkingTargetsByIds3` | Linkage targets linked to multiple articles | No |

**MVP picks**: `getArticles`, `getArticleDirectSearchAllNumbersWithState`, `getOEArticlesByVIN`, `getAssignedArticlesByIds6`, `getDirectArticlesByIds6`

### 3. Catalog Browsing & Navigation (8 ops)

Assembly groups (product trees) and shortcuts — how users browse the catalog:

| Operation | Description |
|-----------|-------------|
| `getShortCuts2` | Shortcut categories (e.g., "Brake System", "Engine") for a linkage target |
| `getChildNodesAllLinkingTarget2` | Child assembly group nodes under a parent |
| `getChildNodesPattern` / `v2` | Assembly group node patterns |
| `getCriteria2` | Search criteria (attributes like diameter, width, voltage) |
| `getCriteriaDialogAttributs` | Dialog criteria attributes |
| `getVendorIds2` | Vendor/manufacturer IDs with linked article/vehicle counts |
| `getMarkById` | Mark/brand details by ID |
| `getKeyValues` | Key table value lookup |

**MVP picks**: `getShortCuts2`, `getChildNodesAllLinkingTarget2`, `getCriteria2`

### 4. Engine & Axle (10 ops)

Dedicated sub-catalogs for engine parts and axle parts:

| Operation | Description |
|-----------|-------------|
| `getMotorIdsByManuIdCriteria2` | Engine IDs by manufacturer + criteria |
| `getMotorsByCarTypeManuIdTerm2` | Engine search by car type + text |
| `getMotorByIds2` / `getMotorByIds3` | Engine details |
| `getAxleIdByTypeManCriteria3` | Axle IDs by type + manufacturer + criteria |
| `getAxleByIds2` / `getAxleByIds3` | Axle details |
| `getAxleKeyNumbers` | Axle key number lookup |
| `getAxleIdByKeyNumber` | Axle by key number |
| `getAxleBrakeSizes` | Axle brake size lookup |

**MVP picks**: `getMotorByIds3`, `getAxleByIds3` (deferred — only if CV/HCV is in scope)

### 5. Reference Data (7 ops)

Static/configuration data needed to use the API:

| Operation | Description |
|-----------|-------------|
| `getManufacturers` / `getManufacturers2` | List of vehicle manufacturers (manuId → manuName) |
| `getModelSeries` / `getModelSeries2` | Model series for a manufacturer (modelId, years) |
| `getBrands` | Aftermarket brands with addresses, logos, certification status |
| `getAmBrands` | Aftermarket brands (different subset than getBrands) |
| `getAmBrandAddress` | Aftermarket brand address details |
| `getLanguages` | Available language codes |
| `getCountries` | Available country codes |
| `getCountryGroups` | Country groups |

**MVP picks**: `getManufacturers`, `getModelSeries`, `getBrands`, `getLanguages`, `getCountries`

### 6. System & Utility (5 ops)

Version, autocomplete, and management:

| Operation | Description |
|-----------|-------------|
| `getVersion` | Data version (supplier + reference data) |
| `getPegasusVersionInfo` / `getPegasusVersionInfo2` | Build version info (newer API) |
| `getAutoCompleteSuggestions` | Text autocomplete for search queries |
| `addDynamicAddress` | Register dynamic IP address |
| `addDynamicAPIKey` | Register dynamic API key |

**MVP picks**: `getVersion`, `getAutoCompleteSuggestions`

---

## Key Data Types

### Core Entity Types

#### `LinkageTargetDetails` (lines 607-997)
The **universal vehicle/engine/axle** result type returned by `getLinkageTargets`. Contains **40+ fields** that apply conditionally based on linkage target type:

- **Common**: `linkageTargetId`, `linkageTargetType`, `description`, `mfrId`, `mfrName`, `mfrShortName`, `beginYearMonth`/`endYearMonth`
- **Vehicle/PC**: `vehicleModelSeriesId/Name`, `vehicleSalesDescription`, `vehicleBodyTypes`, `vehicleImages`, `kbaNumbers`, `driveType`, `bodyStyle`, `fuelType`, `horsePower`, `kiloWatts`, `cylinders`, `capacityCC/Liters`, `valves`, `vehiclesInOperation`
- **HMD**: `hmdMfrModelId/Name`
- **Engine**: `aspiration`, `cylinderDesign`, `coolingType`, `boreDiameter`, `stroke`, `engineConstructionType`, `valveControl`, `crankshaftBearings`, `compressionFrom/To`, `emissionStandard`, `performance`
- **CV**: `tonnage`, `axleConfiguration`, `engines`, `axles`, `cabs`, `secondaryTypes`
- **Axle**: `axleStyle`, `axleType`, `axleBody`, `wheelMounting`, `axleLoadFromKg/ToKg`, `axleBodyTypes`, `brakeType`, `wheelBases`

#### `ArticleRecord` (lines 1591-1688)
The full article with all optional includes:

| Field | Type | Notes |
|-------|------|-------|
| `dataSupplierId` | long | |
| `articleNumber` | string | |
| `mfrId` / `mfrName` | long/string | Manufacturer |
| `misc` | MiscArticleDataRecord | Status, packaging, remanufactured flag |
| `genericArticles` | GenericArticleRecord[] | Category + assembly group |
| `articleText` | ArticleTextRecord[] | Descriptive texts |
| `gtins` | string[] | GTIN/EAN numbers |
| `tradeNumbersDetails` | TradeNumberDetailsRecord[] | Trade numbers with display flag |
| `oemNumbers` | ArticleRefRecord[] | OE cross-references |
| `replacesArticles` / `replacedByArticles` | ArticleRefRecord[] | Supersession chain |
| `articleCriteria` | CriteriaRecord[] | Technical attributes |
| `linkages` | ArticleLinkageRecord[] | Vehicle linkages with criteria |
| `partsList` | PartsListRecord[] | Kit components |
| `accessoryList` | AccessoryListRecord[] | Accessory items |
| `pdfs` | PDFRecord[] | Documents |
| `images` | ImageRecord[] | Images (50-3200px, 360º) |
| `comparableNumbers` | ArticleRefRecord[] | Cross-reference numbers |
| `links` | LinkRecord[] | External URLs |
| `prices` | PriceRecord[] | Price information |
| `searchQueryMatches` | SearchQueryMatch[] | Which field matched the query |

#### `GenericArticleRecord` (line 1707)
- `genericArticleId`, `genericArticleDescription` (e.g., "Brake Pad", "Oil Filter")
- `assemblyGroupNodeId`, `assemblyGroupName` (where in the product tree)
- `legacyArticleId` (v3 article ID)
- `linkageTargetTypes` (which vehicle types this generic article applies to)

#### `CriteriaRecord` (line 299)
- `criteriaId`, `criteriaDescription` (e.g., "Diameter", "Width")
- `criteriaAbbrDescription`, `criteriaUnitDescription`
- `criteriaType` (K = key table, N = numeric, etc.)
- `rawValue`, `formattedValue`
- `isMandatory`, `isInterval`

### Reference Data Types

| Type | Key fields |
|------|-----------|
| `brandsRecord` | `dataSupplierId`, `mfrId`, `mfrName`, `addressDetails`, `dataSupplierStatus`, `dataSupplierLogo` |
| `modelSeriesRecord` | `modelId`, `modelname`, `yearOfConstrFrom`, `yearOfConstrTo` |
| `languagesRecord` | language code + description |
| `countriesRecord` | country code + description |
| `shortCuts2Record` | `shortCutId`, `shortCutName` (assembly group shortcut label) |
| `vendorIds2Record` | `manuId`, `manuName`, `vendorName`, `linkedArticles`, `linkedCars` |
| `versionResponse` | `supplierDataVersion`, `referenceDataVersion`, `buildDate`, `buildVersion` |

### Wrapper Types

- **`integerList`**: Wraps arrays as `{"array": [values]}` for parameters like `carIds`, `articleId`
- **`*RecordSeq`**: Response wrapper: `{"array": [...]}` — used by legacy operations
- **Modern response**: Direct field arrays (used by `getArticles`, `getOEArticlesByVIN`, `getLinkageTargets`)

---

## Two Response Envelope Patterns

### Pattern A: Legacy SOAP-Style (majority of operations)
```json
{
  "data": {
    "array": [
      { "carId": 123, ... }
    ]
  },
  "status": 200,
  "statusText": null
}
```
Used by: `getVehicleByIds3`, `getManufacturers`, `getModelSeries`, `getBrands`, `getShortCuts2`, `getMotorByIds3`, `getAxleByIds3`, `getArticleDirectSearchAllNumbersWithState`, `getAssignedArticlesByIds6`, etc.

### Pattern B: Modern Response (newer operations)
```json
{
  "totalMatchingArticles": 1500,
  "maxAllowedPage": 50,
  "articles": [...],
  "dataSupplierFacets": {...},
  "status": 200,
  "statusText": "OK"
}
```
Used by: `getArticles`, `getOEArticlesByVIN`, `getLinkageTargets`

**Implication**: The client must handle both patterns. A unified response wrapper is critical.

---

## Pagination

Used by search-heavy operations (`getArticles`, `getOEArticlesByVIN`, `getLinkageTargets`):

| Parameter | Type | Default | Notes |
|-----------|------|---------|-------|
| `perPage` | int | 10 | Max is 100 |
| `page` | int | 1 | 1-based |
| `maxAllowedPage` | int | n/a | Response field — hard limit, ~10K results |
| `linkagesPerPage` / `linkagesPage` | int | 10 | Separate pagination for nested linkages (getArticles only) |

**Critical constraint**: You can only page through the first ~10,000 results. Queries returning more need to be narrowed with filters.

---

## Potential Challenges

### 1. Dual Response Envelope
Two different JSON structures. Must be unified in the client.
**Mitigation**: Single `TecdocResponse[T]` generic that normalizes both patterns.

### 2. Versioned Operations
Many operations have v2-v7. The spec doesn't document differences clearly — only the XSD reveals them.
**Mitigation**: Always use the highest-numbered version. Map old/new with deprecation warnings.

### 3. Massive ArticleRecord
The `getArticles` response with `includeAll=true` returns 20+ nested arrays per article. One article can be kilobytes of JSON.
**Mitigation**: Never use `includeAll`. Always explicitly set the include flags needed. Implement lazy/incremental loading patterns in the client.

### 4. Pagination Limit
~10,000 result hard limit on pagination. Queries returning more than that must be filtered more aggressively.
**Mitigation**: Surface this in the client — provide `maxAllowedPage` tracking and suggest filter refinements.

### 5. Array Parameter Wrapping
Some parameters (like `carIds`, `motorIds`) use `integerList` which wraps arrays as `{"array": [...]}`.
**Mitigation**: Handle this in the serialization layer. Detect `integerList` usage and auto-wrap.

### 6. Rate Limiting / API Key Management
Unknown rate limits — documentation doesn't specify them. Dynamic API key registration exists (`addDynamicAPIKey`, `addDynamicAddress`).
**Mitigation**: Implement retry with exponential backoff. Support IP whitelist registration. Monitor `status` codes.

### 7. Nullability
Almost every field is optional (`minOccurs=0`). Responses can have deeply nested nulls.
**Mitigation**: Pydantic models with `Optional[...]` everywhere. Use `exclude_none=True` for clean output.

### 8. Key Tables
Many fields reference "key tables" (e.g., Key Table 83 = Brake Type). The API has `getKeyValues` but usage is unclear.
**Mitigation**: Map known key table IDs statically. `getKeyValues` integration as enhancement.

---

## MVP Scope

### Essential for initial release

**Reference data** (required to use anything else):
- `getManufacturers` / `getManufacturers2`
- `getModelSeries`
- `getLanguages`
- `getCountries`

**Vehicle search** (entry point for parts lookup):
- `getLinkageTargets` — universal vehicle/engine/axle search
- `getVehicleByIds3` — vehicle details after selection

**Article search** (core business value):
- `getArticles` — flagship article search with filters
- `getArticleDirectSearchAllNumbersWithState` — cross-reference lookup
- `getAssignedArticlesByIds6` — vehicle-linked article details

**Catalog navigation** (browsing):
- `getShortCuts2` — shortcut categories
- `getChildNodesAllLinkingTarget2` — assembly group tree

**System**:
- `getVersion` — data freshness check
- `getAutoCompleteSuggestions` — search UX

### Nice-to-have (Phase 2)
- `getOEArticlesByVIN` — OE parts with aftermarket cross-reference
- `getVehiclesByVIN` / `getVehicleDataByVINExt` / `getPartsByVINExt` — VIN decoding
- `getGenericArticles` / `getGenericArticlesByManufacturer6` — article category listing
- `getBrands` — aftermarket brand details
- Engine/Axle sub-catalogs (`getMotorByIds3`, `getAxleByIds3`, etc.)

### Deferred (Phase 3+)
- `addDynamicAddress` / `addDynamicAPIKey` — IP management
- `getArticlePartList` / `getArticleAccessoryList4` — parts lists
- Deep linking operations (articleLinkedAllLinkingTarget variants)
- All v4/v7 article detail operations (opt-in as needed)

---

## Recommended Project Structure

```
tecdoc-client-initial/
├── pyproject.toml          # uv-managed, httpx + pydantic
├── src/
│   └── tecdoc_client/
│       ├── __init__.py
│       ├── _client.py      # Core HTTP client (X-API-Key, retry, base URL)
│       ├── _types.py        # Shared type aliases (Provider=10, Lang="en", Country="DE")
│       ├── _envelope.py     # Unified response envelope unwrapping
│       ├── models/          # Pydantic v2 models
│       │   ├── __init__.py
│       │   ├── _base.py     # Base models (Sort, Pagination, StatusResponse)
│       │   ├── vehicle.py   # LinkageTargetDetails, VehicleByIds3Record, etc.
│       │   ├── article.py   # ArticleRecord, ArticleRefRecord, etc.
│       │   ├── reference.py # Manufacturer, ModelSeries, Brand, Language, Country
│       │   ├── catalog.py   # ShortCut, ChildNode, GenericArticle, AssemblyGroup
│       │   ├── criteria.py  # CriteriaRecord, CriteriaFilter, CriteriaFacetCounts
│       │   └── assets.py    # ImageRecord, PDFRecord, LinkRecord, PriceRecord
│       ├── operations/      # One module per API group
│       │   ├── __init__.py
│       │   ├── vehicle.py   # getLinkageTargets, getVehicleByIds3, getVehiclesByVIN
│       │   ├── article.py   # getArticles, getArticleDirectSearchAllNumbersWithState
│       │   ├── reference.py # getManufacturers, getModelSeries, getBrands, etc.
│       │   ├── catalog.py   # getShortCuts2, getChildNodesAllLinkingTarget2
│       │   └── system.py    # getVersion, getAutoCompleteSuggestions
│       └── client.py        # Public API — composes operations into TecdocClient class
├── tests/
│   ├── conftest.py          # Fixtures: mock responses, test constants
│   ├── test_models/         # Schema validation tests
│   ├── test_operations/     # Per-operation integration tests (with recorded fixtures)
│   └── test_client.py       # Client composition tests
└── scripts/
    └── explore_api.py       # Ad-hoc exploration script (not committed)
```

### Design Principles

1. **Pydantic v2 as the schema layer**: Every request param and response field is a typed Pydantic model. This gives us validation, serialization, and IDE autocomplete for free.

2. **Thin operations layer**: Each operation module is a single function that takes typed params, builds the request dict, calls `_client.post()`, and returns typed models. No business logic in the operations layer.

3. **Unified envelope handling**: `_envelope.py` detects Pattern A (`data.array`) vs Pattern B (direct arrays) and normalizes both to `list[T]`. This is transparent to callers.

4. **No framework**: Pure httpx + pydantic. No dependency injection, no ORM, no FastAPI. This is a library, not a service.

5. **Constants as typed module**: All hardcoded values (provider=10, articleCountry="DE", lang="en") live in `_types.py` as `Final` constants or a `TecdocDefaults` config object.

6. **Include flags as enum-style params**: The 40+ boolean include flags on `getArticles` become a `ArticleInclude` TypedDict or dataclass for ergonomic usage: `client.get_articles(query="...", include=ArticleInclude(oem_numbers=True, prices=True))`.

---

## Ready for Proposal

**Yes.** This exploration provides enough detail to proceed with:
1. A proposal document defining scope, architecture decisions, and data model
2. Delta specs with Given/When/Then scenarios for each operation group
3. A technical design with sequence diagrams for the dual-envelope unwrapping and pagination
4. Task breakdown for phased implementation
