# Tasks: Complete Article Search Capabilities

## Review Workload Forecast

Decision needed before apply: No
Chained PRs recommended: No
Chain strategy: size-exception
400-line budget risk: High

> Estimated 550-700 production lines, ~1100 with tests. Exceeds the 400-line default; user-elected `single-pr` is accepted as `size-exception`. No `client.py` wiring needed — `TecdocClient.articles` exposes the service directly, so any new method is reachable through the existing property.

### Suggested Work Units (fallback if size-exception is rejected)

| Unit | Goal | Likely PR | Focused test command | Runtime harness | Rollback boundary |
|------|------|-----------|----------------------|-----------------|-------------------|
| 1 | Models + enums + utils foundation | PR 1 | `pytest tests/test_models.py tests/test_article_models.py -k "ArticleRecord or split_batch"` | `python -c "from tecdoc_client.models.article import ArticleRecord; ArticleRecord(articleId=1)"` | Revert `models/article.py`, `enums.py`, `utils.py` to Phase 1 |
| 2 | Service methods + tests | PR 2 | `pytest tests/test_article_service.py -v` | `python -c "from tecdoc_client import TecdocClient; print(TecdocClient('k','https://x').articles)"` | Revert `services/article_service.py` only; stub stays intact |

## Phase 1: Enums & Utilities (Foundation)

- [x] 1.1 Add `ArticleIncludeFlag` StrEnum (40+ members, e.g. `INCLUDE_PRICES = "includePrices"`) in `enums.py`
- [x] 1.2 Add `ArticleDetailMode` StrEnum with `OVERVIEW = "overview"` and `DETAIL = "detail"` in `enums.py`
- [x] 1.3 Add `split_batch(values, chunk_size=25)` helper in `utils.py` (returns `list[list[Any]]`)
- [x] 1.4 Add 15 nested article models in `models/article.py`: `ArticleDocument`, `OENumber`, `UsageNumber`, `ArticleRef`, `EANumber`, `ArticleCriteria`, `ArticleLinkage`, `PartsListRecord`, `AccessoryListRecord`, `TradeNumber`, `ArticleText`, `GenericArticleRef`, `SearchQueryMatch`, `MiscArticleDataRecord`; expand `ArticlePrice`

## Phase 2: Core Model Expansion

- [x] 2.1 Expand `ArticleRecord` from 12 stub fields to 25+ fields with all 15 nested list types (all `Optional`, `extra="allow"`)
- [x] 2.2 Add `ArticleSearchResult` BaseModel with `articles`, `total_matching_articles`, `max_allowed_page` (follow `LinkageTargetResult` pattern)
- [x] 2.3 Update `models/__init__.py` to export all new article types and `ArticleSearchResult`

## Phase 3: Service Implementation (Sync + Async)

- [x] 3.1 Add `get_articles` to both `ArticleService` and `AsyncArticleService` — Pattern B via `_request_raw`, 40+ include flags, page/per_page, all search criteria
- [x] 3.2 Add `get_assigned_articles` (overview/detail mode, `articleIdPairs` via `build_array_param`, flags only in detail)
- [x] 3.3 Add `get_direct_articles` using `split_batch(article_ids, 25)` to auto-chunk and concatenate results
- [x] 3.4 Add `get_article_part_list`, `get_article_accessory_list`, `get_article_linkages` (call v3 + v4 variants, `article_id` + `article_link_id`, pagination for linkages)

## Phase 4: Testing

- [x] 4.1 Unit tests for `split_batch` (sizes 0/25/26/50/100) and `ArticleIncludeFlag` serialization
- [x] 4.2 Model parsing tests for all 15 nested types + expanded `ArticleRecord` (alias mapping, `extra="allow"`, round-trip)
- [x] 4.3 Service tests: `get_articles` (pagination metadata, flag dict serialization, empty array)
- [x] 4.4 Service tests: `get_assigned_articles` (overview skips flags, detail includes flags, `articleIdPairs` wrapping)
- [x] 4.5 Service tests: `get_direct_articles` (batch splitting at 25/26/50 boundary, exact API call count)
- [x] 4.6 Service tests: `get_article_part_list`, `get_article_accessory_list`, `get_article_linkages` (v3 + v4)
- [x] 4.7 Async tests for `get_articles` and `get_direct_articles` (mirroring sync coverage)

## Phase 5: Verification

- [x] 5.1 Run mypy strict + ruff lint — fix any reported issues across modified and new files
- [x] 5.2 Run full pytest suite — all green; existing `search_articles` stub still passes
