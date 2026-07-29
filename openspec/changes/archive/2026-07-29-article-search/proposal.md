# Proposal: Complete Article Search Capabilities

## Intent

Expand `ArticleService` from a single stub operation to the full article search API — 6 operations covering search, vehicle-linked articles, direct lookup, parts lists, accessories, and linkage targets. Replace the 12-field `ArticleRecord` skeleton with the complete model (20+ nested types) matching the TecdocToCat Pegasus 3.0 XSD.

## Scope

### In Scope
- **Full ArticleRecord**: expand from 12 flat fields to all nested types (prices, documents, OE numbers, usage numbers, replaced/replaced-by, EANs, criteria, linkages, parts lists, accessories, trade numbers, texts, generic articles)
- **getArticles**: flagship search with 40+ boolean include flags, multiple search criteria, pagination
- **getAssignedArticlesByIds6**: vehicle-linked articles (overview + detail modes, articleIdPairs wrapping)
- **getDirectArticlesByIds6**: direct number search with batch splitting (max 25 IDs/call)
- **getArticlePartList**: assembly component tree
- **getArticleAccessoryList4**: accessory list for an article
- **getArticleLinkedAllLinkingTarget3 / 4**: article-to-vehicle/engine/axle linkages

### Out of Scope
- Automatic pagination traversal (callers iterate manually, same as Phase 1)
- Article image/PDF download (return URLs only)
- getArticleDirectSearchAllNumbersWithState — already delivered as stub, left as-is

## Capabilities

> Contract for sdd-spec. Research `openspec/specs/` before filling in.

### New Capabilities
- `article-search`: 6 article service operations with full request/response models, batch handling, and include-flag support

### Modified Capabilities
- `pydantic-models`: `ArticleRecord` expands from 12 stub fields to 20+ nested model types. New inner models: `ArticlePrice`, `ArticleDocument`, `OENumber`, `UsageNumber`, `ArticleRef`, `EANumber`, `ArticleCriteria`, `ArticleLinkage`, `PartsListRecord`, `AccessoryListRecord`, `TradeNumber`, `ArticleText`, `GenericArticleRef`, `SearchQueryMatch`

## Approach

Follow Phase 1 patterns exactly: `BaseService`/`AsyncBaseService` parent classes, `_request`/`_request_raw` for transport, `_map_results` for parsing, snake_case → camelCase aliasing on all models, `extra="allow"` tolerance. getArticles uses Pattern B envelope — surface pagination via `_request_raw`. Batch-split `getDirectArticlesByIds6` at service level (auto-chunk >25 IDs). Use `build_array_param` for articleIdPairs wrapping.

| Area | Impact | Description |
|------|--------|-------------|
| `models/article.py` | Modified | Full ArticleRecord + 15 new nested models |
| `services/article_service.py` | Modified | 6 new methods on both sync/async classes |
| `enums.py` | Modified | Add `ArticleIncludeFlag` enum (40+ flags) |
| `tests/test_article_service.py` | New | Service-level tests with mocked transport |
| `tests/test_article_models.py` | New | Model parsing tests from fixture JSON |

## Risks

| Risk | Likelihood | Mitigation |
|------|------------|------------|
| Model complexity (20+ nested types) causes validation failures on real responses | Med | `extra="allow"` on all models; all fields `Optional`; parse real API fixtures first |
| getArticles include flags combinatorial explosion in tests | Low | Test 3 representative flag sets: overview, detail, full; document all flags |
| Batch-splitting logic for getDirectArticlesByIds6 gets boundary bugs | Low | Dedicated unit test for chunk_size=25 edge cases |

## Rollback Plan

All changes are additive to the existing stub. Revert to the previous `article_service.py` and `article.py` — the Phase 1 `search_articles` stub remains unaffected. No migration needed.

## Dependencies

- Phase 1 foundation (HTTP transport, auth, retry, envelope normalization) — already delivered
- `utils.build_array_param` — already exists

## Success Criteria

- [ ] All 20+ nested ArticleRecord model types parse real API fixtures without errors
- [ ] getArticles returns typed ArticleRecord with correct pagination metadata
- [ ] getAssignedArticlesByIds6 handles both overview and detail mode
- [ ] getDirectArticlesByIds6 auto-chunks >25 IDs transparently
- [ ] All 6 operations work on both sync and async clients
- [ ] Existing `search_articles` stub continues to work unchanged
