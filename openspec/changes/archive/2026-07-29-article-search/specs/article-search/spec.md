# Article Search Specification

## Purpose

Six article search operations covering flagship search, vehicle-linked articles, direct lookup, parts lists, accessories, and linkage targets. All operations return typed `ArticleRecord` (or related) models and support both sync and async clients.

## Requirements

| ID | Requirement |
|----|-------------|
| RQ-6.1 | `get_articles` MUST call the `getArticles` API operation and return a list of `ArticleRecord` models. |
| RQ-6.2 | `get_articles` MUST accept 40+ boolean include flags via an `ArticleIncludeFlag` StrEnum (e.g. `INCLUDE_PRICES`, `INCLUDE_DOCUMENTS`, `INCLUDE_OE_NUMBERS`, `INCLUDE_CRITERIA`, `INCLUDE_LINKAGES`, `INCLUDE_PARTS_LIST`, `INCLUDE_ACCESSORY_LIST`). |
| RQ-6.3 | `get_articles` MUST support multiple search criteria: `article_number`, `mfr_id`, `generic_article_id`, `number_type`, `search_exact`, `brand_id`, and `lang`. |
| RQ-6.4 | `get_articles` MUST support pagination (`page`, `per_page`) and return `total_matching_articles` and `max_allowed_page` from the Pattern B response envelope. |
| RQ-6.5 | `get_articles` MUST use `_request_raw` to access pagination metadata alongside the normalized article array. |
| RQ-6.6 | `get_assigned_articles_by_ids6` MUST call `getAssignedArticlesByIds6` and accept `car_id` + `article_id` pairs wrapped via `build_array_param`. |
| RQ-6.7 | `get_assigned_articles_by_ids6` MUST support two modes: `overview` (basic fields) and `detail` (full nested data via include flags). |
| RQ-6.8 | `get_assigned_articles_by_ids6` MUST accept an `include_flags` parameter (list of `ArticleIncludeFlag`) that is serialized as comma-separated values in the request. |
| RQ-6.9 | `get_direct_articles_by_ids6` MUST call `getDirectArticlesByIds6` with a list of article IDs. |
| RQ-6.10 | `get_direct_articles_by_ids6` MUST auto-split input lists exceeding 25 IDs into multiple sequential API calls and concatenate results. |
| RQ-6.11 | `get_direct_articles_by_ids6` MUST accept `include_flags` (list of `ArticleIncludeFlag`) and serialize them identically to RQ-6.8. |
| RQ-6.12 | `get_article_part_list` MUST call `getArticlePartList` with `article_id` and `article_link_id` and return a list of `PartsListRecord` models. |
| RQ-6.13 | `get_article_accessory_list4` MUST call `getArticleAccessoryList4` with `article_id` and `article_link_id` and return a list of `AccessoryListRecord` models. |
| RQ-6.14 | `get_article_linked_all_linking_target3` MUST call `getArticleLinkedAllLinkingTarget3` and return a list of `LinkageTargetDetails` models with pagination support. |
| RQ-6.15 | `get_article_linked_all_linking_target4` MUST call `getArticleLinkedAllLinkingTarget4` (extended variant) with the same signature and return type as RQ-6.14. |
| RQ-6.16 | All six operations MUST be available on both `ArticleService` (sync) and `AsyncArticleService` (async). |
| RQ-6.17 | The existing `search_articles` stub MUST remain unchanged and continue to work. |
| RQ-6.18 | `ArticleIncludeFlag` MUST be a StrEnum with 40+ members matching the API's boolean flag names (e.g. `"includePrices"`, `"includeDocuments"`). |

## Scenarios

### Scenario: getArticles with overview flags

- **GIVEN** a mock server returns `{"articles": [{...}], "totalMatchingArticles": 100, "maxAllowedPage": 10, "status": 200}`
- **WHEN** `get_articles(article_number="ABC", include_flags=[ArticleIncludeFlag.INCLUDE_PRICES])` is called with `page=1, per_page=20`
- **THEN** the request body includes `"includePrices": true` and `"page": 1, "perPage": 20`
- **AND** the result is a list of `ArticleRecord` with `total_matching_articles == 100` and `max_allowed_page == 10`

### Scenario: getArticles with detail flags returns nested data

- **GIVEN** a mock server returns articles with nested `prices`, `documents`, `oeNumbers` arrays
- **WHEN** `get_articles` is called with `INCLUDE_PRICES`, `INCLUDE_DOCUMENTS`, `INCLUDE_OE_NUMBERS`
- **THEN** each `ArticleRecord` has populated `prices`, `documents`, and `oe_numbers` lists
- **AND** nested items are parsed into their respective models (`ArticlePrice`, `ArticleDocument`, `OENumber`)

### Scenario: getAssignedArticlesByIds6 in overview mode

- **GIVEN** `pairs = [(car_id=100, article_id=200)]`
- **WHEN** `get_assigned_articles_by_ids6(pairs, mode="overview")` is called
- **THEN** the request body contains `"articleIdPairs": {"array": [{"carId": 100, "articleId": 200}]}`
- **AND** the result is a list of `ArticleRecord` with basic fields only

### Scenario: getAssignedArticlesByIds6 in detail mode with include flags

- **GIVEN** `pairs = [(car_id=100, article_id=200)]` and `include_flags=[INCLUDE_CRITERIA, INCLUDE_LINKAGES]`
- **WHEN** `get_assigned_articles_by_ids6(pairs, mode="detail", include_flags=...)` is called
- **THEN** the request body includes `"includeCriteria": true, "includeLinkages": true`
- **AND** the result contains nested `criteria` and `linkages` data

### Scenario: getDirectArticlesByIds6 with ≤25 IDs

- **GIVEN** `article_ids = [1, 2, 3, ..., 25]` (exactly 25)
- **WHEN** `get_direct_articles_by_ids6(article_ids)` is called
- **THEN** exactly one API call is made
- **AND** the request body contains `"articleIds": {"array": [1, 2, ..., 25]}`

### Scenario: getDirectArticlesByIds6 auto-splits >25 IDs

- **GIVEN** `article_ids = list(range(1, 51))` (50 IDs)
- **WHEN** `get_direct_articles_by_ids6(article_ids)` is called
- **THEN** two API calls are made: first with IDs 1-25, second with IDs 26-50
- **AND** the returned list is the concatenation of both responses

### Scenario: getDirectArticlesByIds6 boundary — 26 IDs

- **GIVEN** `article_ids = list(range(1, 27))` (26 IDs)
- **WHEN** `get_direct_articles_by_ids6(article_ids)` is called
- **THEN** two API calls are made: first with 25 IDs, second with 1 ID
- **AND** the total result count is 26 (or fewer if some are not found)

### Scenario: getArticlePartList returns assembly components

- **GIVEN** a mock server returns `{"data": {"array": [{"partId": 1, "partName": "Bolt"}]}}`
- **WHEN** `get_article_part_list(article_id=100, article_link_id=200)` is called
- **THEN** the request body contains `"articleId": 100, "articleLinkId": 200`
- **AND** the result is a list of `PartsListRecord` models

### Scenario: getArticleAccessoryList4 returns accessories

- **GIVEN** a mock server returns accessory data with `accessoryId`, `accessoryName`, `accessoryNumber`
- **WHEN** `get_article_accessory_list4(article_id=100, article_link_id=200)` is called
- **THEN** the result is a list of `AccessoryListRecord` models

### Scenario: getArticleLinkedAllLinkingTarget3 with pagination

- **GIVEN** a mock server returns linkage targets with `totalMatchingArticles: 50`
- **WHEN** `get_article_linked_all_linking_target3(article_id=100, page=2, per_page=10)` is called
- **THEN** the request includes `"page": 2, "perPage": 10`
- **AND** the result includes pagination metadata

### Scenario: Empty result returns empty list

- **GIVEN** the API returns an empty array for any article search operation
- **WHEN** the operation is called
- **THEN** the result is `[]` (not `None`)

### Scenario: Existing search_articles stub unchanged

- **GIVEN** the Phase 1 `search_articles` method exists
- **WHEN** `search_articles(article_number="XYZ")` is called
- **THEN** it still calls `getArticleDirectSearchAllNumbersWithState` and returns `list[ArticleSummary]`
- **AND** no existing behavior is broken
