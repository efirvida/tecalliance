# Delta for pydantic-models

## MODIFIED Requirements

### Requirement: RQ-3.4 — Full ArticleRecord Model

`ArticleRecord` MUST include all fields from XSD lines 1591-1688: `article_number`, `mfr_id`, `mfr_name`, `misc`, `generic_articles`, `article_text`, `gtins`, `trade_numbers_details`, `oem_numbers`, `replaces_articles`, `replaced_by_articles`, `article_criteria`, `linkages`, `parts_list`, `accessory_list`, `pdfs`, `images`, `comparable_numbers`, `links`, `prices`, `search_query_matches`, `usage_numbers`, `ean_numbers`, `documents`, `has_oe_number`, `has_documents`, `has_prices`, `has_usage_number`.

All nested array fields MUST reference their dedicated nested model type (e.g. `prices: list[ArticlePrice] | None`, `oem_numbers: list[OENumber] | None`).

(Previously: `ArticleRecord` had only 12 flat fields — `article_id`, `article_number`, `mfr_id`, `mfr_name`, `article_link_id`, `generic_article_id`, `article_norm_name`, `article_norm_name_english`, `article_text`, `has_oe_number`, `has_documents`, `has_prices`, `has_usage_number` — with no nested model references.)

#### Scenario: Parse ArticleRecord with nested arrays

- **GIVEN** a JSON response with `articleNumber`, `mfrName`, and nested `oemNumbers: [{"refNumber": "12345"}]`, `prices: [{"price": 29.99, "currency": "EUR"}]`, `documents: [{"documentType": "TDS", "url": "https://..."}]`
- **WHEN** parsed into `ArticleRecord`
- **THEN** `article_record.article_number == "12345"` (alias mapping)
- **AND** `article_record.oem_numbers[0].ref_number == "12345"` (nested `OENumber` model)
- **AND** `article_record.prices[0].price == 29.99` (nested `ArticlePrice` model)
- **AND** `article_record.documents[0].document_type == "TDS"` (nested `ArticleDocument` model)

#### Scenario: Parse ArticleRecord with all optional nested types absent

- **GIVEN** a JSON response with only `articleNumber` and `mfrName` (no nested arrays)
- **WHEN** parsed into `ArticleRecord`
- **THEN** all nested list fields are `None`
- **AND** `article_record.article_number` and `article_record.mfr_name` are populated

#### Scenario: Unknown fields in nested models are tolerated

- **GIVEN** the API returns a new field `futureNestedField` inside `prices`
- **WHEN** the response is parsed
- **THEN** parsing succeeds without error (`extra="allow"` on all nested models)

### Requirement: RQ-3.5 — Expanded Nested Model Types

The following nested record types MUST each be a separate Pydantic model with `populate_by_name=True`, `extra="allow"`, and all fields `Optional` with `Field(alias="camelCase")`:

| Model | Key Fields |
|-------|-----------|
| `ArticlePrice` | `price`, `currency`, `price_type`, `valid_from`, `valid_to`, `quantity_from`, `quantity_to` |
| `ArticleDocument` | `document_type`, `url`, `title`, `file_name`, `file_size` |
| `OENumber` | `ref_number`, `mfr_id`, `mfr_name` |
| `UsageNumber` | `usage_number`, `description` |
| `ArticleRef` | `article_id`, `article_number`, `mfr_id`, `mfr_name`, `quantity` |
| `EANumber` | `ean_number`, `type` |
| `ArticleCriteria` | `criteria_id`, `criteria_name`, `criteria_value`, `criteria_unit`, `is_numeric` |
| `ArticleLinkage` | `linkage_target_id`, `linkage_target_type`, `from_linkage_target_id`, `generic_article_id` |
| `PartsListRecord` | `part_id`, `part_name`, `part_number`, `quantity`, `part_type` |
| `AccessoryListRecord` | `accessory_id`, `accessory_name`, `accessory_number`, `quantity` |
| `TradeNumber` | `trade_number`, `mfr_id`, `mfr_name` |
| `ArticleText` | `text_type`, `text`, `language` |
| `GenericArticleRef` | `generic_article_id`, `description`, `assembly_group_name` |
| `SearchQueryMatch` | `search_query`, `match_type`, `matched_value` |
| `MiscArticleDataRecord` | `has_oe_number`, `has_documents`, `has_prices`, `has_usage_number`, `has_comparable_numbers` |

(Previously: Only `ArticlePrice` existed as a 4-field stub. No other nested models were defined.)

#### Scenario: All nested models parse from real API fixture

- **GIVEN** a JSON fixture containing all nested array types populated
- **WHEN** parsed into `ArticleRecord`
- **THEN** each nested list is correctly typed (e.g. `list[ArticleCriteria]`, `list[ArticleLinkage]`)
- **AND** no validation errors occur

#### Scenario: Round-trip serialization of nested models

- **GIVEN** an `ArticleCriteria` with `criteria_name="Diameter"`, `criteria_value="200"`, `criteria_unit="mm"`
- **WHEN** serialized with `model_dump(by_alias=True, exclude_none=True)`
- **THEN** output is `{"criteriaName": "Diameter", "criteriaValue": "200", "criteriaUnit": "mm"}`

## ADDED Requirements

### Requirement: RQ-3.10 — ArticleIncludeFlag Enum

An `ArticleIncludeFlag` StrEnum MUST be defined in `enums.py` with 40+ members mapping Python names to API camelCase flag strings (e.g. `INCLUDE_PRICES = "includePrices"`, `INCLUDE_DOCUMENTS = "includeDocuments"`, `INCLUDE_OE_NUMBERS = "includeOENumbers"`).

#### Scenario: Enum value serializes to API flag name

- **GIVEN** `flag = ArticleIncludeFlag.INCLUDE_PRICES`
- **WHEN** `flag.value` is accessed
- **THEN** the value is `"includePrices"`

#### Scenario: All 40+ flags are defined

- **GIVEN** the `ArticleIncludeFlag` enum
- **WHEN** `len(ArticleIncludeFlag)` is evaluated
- **THEN** the result is ≥ 40
