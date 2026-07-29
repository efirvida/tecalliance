# Design: Complete Article Search Capabilities

## Technical Approach

Extend `ArticleService` and `AsyncArticleService` with 6 operations following Phase 1 patterns exactly: `_request`/`_request_raw` for transport, `_map_results` for parsing, `build_array_param` for list wrapping, snake_case + `Field(alias="camelCase")` on all models, `extra="allow"` tolerance. The `ArticleRecord` model expands from 12 stub fields to 15 nested model types matching the Pegasus 3.0 XSD.

## Architecture Decisions

| # | Decision | Options | Chosen | Rationale |
|---|----------|---------|--------|-----------|
| 1 | Batch splitting for >25 IDs | (a) service layer, (b) caller responsibility | **(a)** | Transparent to caller; RQ-6.10 mandates auto-chunking |
| 2 | Model file organization | (a) all in `article.py`, (b) sub-module per entity | **(a)** | ~300 lines total, single import for all article types; matches Phase 1 convention |
| 3 | overview/detail mode | (a) bool `detailed`, (b) StrEnum `"overview"|"detail"` | **(b)** | Cleaner API, self-documenting at call site |
| 4 | getArticles response type | (a) `ArticleSearchResult` dataclass, (b) raw list | **(a)** | Pagination metadata (`total_matching_articles`, `max_allowed_page`) needed for iteration |

## Data Flow

**get_direct_articles with 30 IDs → batch split → merge**

```
Client  →  ArticleService.get_direct_articles([1..30])
         →  _split_ids([1..30], chunk=25) → [[1..25], [26..30]]
         →  _request("getDirectArticlesByIds6", {articleIds: {array: [1..25]}})
         →  _request("getDirectArticlesByIds6", {articleIds: {array: [26..30]}})
         →  _map_results(concat_results, ArticleRecord) → list[ArticleRecord]
```

**get_articles with pagination (Pattern B via _request_raw)**

```
Client  →  ArticleService.get_articles(page=2, per_page=20, include_flags=[...])
         →  _request_raw("getArticles", {articleNumber: "ABC", page: 2, perPage: 20, includePrices: true, ...})
         →  (articles_list, raw_response)
         →  ArticleSearchResult(articles=parsed, total=raw["totalMatchingArticles"], max_page=raw["maxAllowedPage"])
```

## File Changes

| File | Action | Description |
|------|--------|-------------|
| `src/tecdoc_client/models/article.py` | Modify | Full `ArticleRecord` (25+ fields) + 15 nested models: `ArticleDocument`, `OENumber`, `UsageNumber`, `ArticleRef`, `EANumber`, `ArticleCriteria`, `ArticleLinkage`, `PartsListRecord`, `AccessoryListRecord`, `TradeNumber`, `ArticleText`, `GenericArticleRef`, `SearchQueryMatch`, `MiscArticleDataRecord`; expand `ArticlePrice` |
| `src/tecdoc_client/enums.py` | Modify | Add `ArticleIncludeFlag` StrEnum (40+ members, e.g. `INCLUDE_PRICES = "includePrices"`) |
| `src/tecdoc_client/services/article_service.py` | Modify | Add 6 methods to both `ArticleService` and `AsyncArticleService`: `get_articles`, `get_assigned_articles`, `get_direct_articles`, `get_article_part_list`, `get_article_accessory_list`, `get_article_linkages` |
| `src/tecdoc_client/utils.py` | Modify | Add `split_batch(values, chunk_size=25)` helper |
| `tests/test_article_models.py` | Create | Model parsing tests from fixture JSON |
| `tests/test_article_service.py` | Create | Service-level tests with mocked transport |

## Interfaces / Contracts

**ArticleRecord** — expands from 12 flat fields to ~25 fields with 15 nested list types. Pattern:

```python
class ArticleRecord(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="allow")
    article_id: int | None = Field(None, alias="articleId")
    article_number: str | None = Field(None, alias="articleNumber")
    mfr_name: str | None = Field(None, alias="mfrName")
    generic_articles: list[GenericArticleRef] | None = Field(None, alias="genericArticles")
    oem_numbers: list[OENumber] | None = Field(None, alias="oemNumbers")
    prices: list[ArticlePrice] | None = Field(None, alias="prices")
    documents: list[ArticleDocument] | None = Field(None, alias="documents")
    criteria: list[ArticleCriteria] | None = Field(None, alias="articleCriteria")
    linkages: list[ArticleLinkage] | None = Field(None, alias="linkages")
    parts_list: list[PartsListRecord] | None = Field(None, alias="partsList")
    accessory_list: list[AccessoryListRecord] | None = Field(None, alias="accessoryList")
    # ... (all fields Optional, extra="allow")
```

**ArticleSearchResult** — returned by `get_articles`:

```python
@dataclass
class ArticleSearchResult:
    articles: list[ArticleRecord]
    total_matching_articles: int | None
    max_allowed_page: int | None
```

**include_flags serialization** — `list[ArticleIncludeFlag]` → dict with `flag.value: True`:

```python
def _serialize_flags(flags: list[ArticleIncludeFlag]) -> dict[str, bool]:
    return {flag.value: True for flag in flags}
```

**Batch split helper** in `utils.py`:

```python
def split_batch(values: list[Any], chunk_size: int = 25) -> list[list[Any]]:
    return [values[i:i + chunk_size] for i in range(0, len(values), chunk_size)]
```

## Testing Strategy

| Layer | What to Test | Approach |
|-------|-------------|----------|
| Unit | Batch splitting (`split_batch` 25/26/50 edge cases) | Parametrized pytest |
| Unit | ArticleIncludeFlag serialization | Assert dict output |
| Unit | Nested model parsing from fixture JSON | Parse real API response fixtures; verify nested types |
| Integration | `get_direct_articles` with 30 IDs | Mock transport, assert 2 API calls, correct concatenation |
| Integration | `get_articles` with include flags | Mock transport, assert flag serialization + pagination extraction |
| Integration | `get_assigned_articles` overview vs detail | Mock transport, assert flag inclusion only in detail mode |

## Threat Matrix

N/A — this is a pure HTTP client library. No shell commands, subprocesses, VCS/PR automation, executable-file classification, or process-integration boundaries.

## Migration / Rollout

All changes are additive to the Phase 1 stub. The existing `search_articles` method is untouched. No data migration required. Rollback: revert `article_service.py` and `article.py` to Phase 1 versions.

## Open Questions

None — all design decisions resolved.
