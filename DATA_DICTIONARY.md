# DATA_DICTIONARY.md

各 CSV 欄位清單（由檔案表頭產生）。欄位語意與判讀規則見 `README.md`、`AGENTS.md` 與 `docs/`。

## data/dongmen_template.csv（3 列）

`school_name`, `public_private`, `district`, `subject`, `metric_name`, `score_112`, `score_113`, `score_114`, `city_112`, `city_113`, `city_114`, `district_avg_112`, `district_avg_113`, `district_avg_114`, `source_url`, `source_page`, `extraction_method`, `confidence`, `missing_reason`, `checked_at`, `notes`

## data/experimental_scores.csv（21 列）

`school_id`, `school_name`, `district`, `public_private`, `subject`, `score_112`, `score_113`, `score_114`, `city_112`, `city_113`, `city_114`, `metric_family`, `special_ed_scope`, `source_url`, `source_page`, `confidence`, `check_status`, `missing_reason`, `checked_at`, `notes`

## data/housing_by_li.csv（456 列）

`district`, `li`, `period_start`, `period_end`, `median_price_per_ping_twd`, `mean_price_per_ping_twd`, `transaction_count`, `sample_flag`, `matching_method`, `source`

## data/li_map_layer.csv（456 列）

`district`, `li`, `mapping_type`, `school_count`, `schools`, `school_ids`, `has_common`, `has_partial`, `composite_eligible_school_count`, `composite_eligible_school_ids`, `composite_gap114_min`, `composite_gap114_max`, `li_choropleth_composite_gap114`, `li_choropleth_reason`, `median_price_per_ping_twd`, `housing_transaction_count`, `housing_sample_flag`, `housing_period_start`, `housing_period_end`

## data/li_school_summary.csv（456 列）

`district`, `li`, `school_count`, `schools`, `school_ids`, `has_common`, `has_partial`, `mapping_type`, `row_count`

## data/school_coordinates.csv（154 列）

`school_id`, `school_name`, `district`, `public_private`, `address`, `address_source`, `lat`, `lng`, `precision`, `coord_source`, `osm_type`, `osm_id`, `matched_name`, `matched_address`, `match_note`, `checked_at`

## data/school_district_li.csv（1252 列）

`school_name_raw`, `school_code`, `matched_school_id`, `matched_school_name`, `match_method`, `li_district`, `li`, `neighborhood_start`, `neighborhood_end`, `neighborhood_end_raw`, `is_whole_li`, `district_type`, `common_schools`, `source_url`, `note`

## data/schools_map.csv（154 列）

`school_id`, `school_name`, `district`, `public_private`, `address`, `lat`, `lng`, `coord_precision`, `coord_source`, `school_site_district`, `school_site_li`, `school_site_li_code`, `has_school_district`, `no_district_reason`, `composite_gap_112`, `composite_gap_113`, `composite_gap_114`, `composite_eligible_114`, `composite_scope`, `composite_metric_mix`, `plan_url`, `gap114_國語`, `eligible114_國語`, `metric_國語`, `effective_scope_國語`, `gap114_英語`, `eligible114_英語`, `metric_英語`, `effective_scope_英語`, `gap114_數學`, `eligible114_數學`, `metric_數學`, `effective_scope_數學`

## data/schools_master.csv（156 列）

`school_id`, `school_name`, `district`, `public_private`, `is_test_entry`, `plan_year`, `spid`, `school_page_url`, `item1_url`, `overall_plan_url`

## data/schools_without_district.csv（14 列）

`school_id`, `school_name`, `district`, `public_private`, `reason_category`, `reason_detail`, `source_url`

## data/scores_all.csv（462 列）

`school_name`, `public_private`, `district`, `subject`, `metric_name`, `score_112`, `score_113`, `score_114`, `city_112`, `city_113`, `city_114`, `district_avg_112`, `district_avg_113`, `district_avg_114`, `source_url`, `source_page`, `extraction_method`, `confidence`, `missing_reason`, `checked_at`, `notes`, `metric_family`, `special_ed_scope`

## data/scores_composite.csv（154 列）

`school_id`, `school_name`, `district`, `public_private`, `composite_gap_112`, `composite_eligible_112`, `composite_ineligible_reason_112`, `composite_gap_113`, `composite_eligible_113`, `composite_ineligible_reason_113`, `composite_gap_114`, `composite_eligible_114`, `composite_ineligible_reason_114`, `composite_eligible`, `composite_scope`, `composite_metric_mix`, `composite_same_metric_family`, `gap114_國語`, `metric_國語`, `effective_scope_國語`, `gap114_英語`, `metric_英語`, `effective_scope_英語`, `gap114_數學`, `metric_數學`, `effective_scope_數學`, `composite_gap_trend_114_112`, `composite_definition`

## data/scores_map_ready.csv（462 列）

`school_id`, `school_name`, `district`, `public_private`, `subject`, `metric_name`, `metric_family`, `special_ed_scope`, `inferred_scope`, `scope_inference`, `effective_scope`, `scope_inference_detail`, `gap_unit`, `confidence`, `missing_reason`, `source_url`, `source_page`, `extraction_method`, `notes`, `benchmark_match`, `benchmark_match_112`, `benchmark_match_113`, `benchmark_match_114`, `benchmark_warning`, `main_layer_eligible`, `main_layer_ineligible_reason`, `eligible_years`, `layer_key`, `score_112`, `city_112`, `gap_112`, `city_mode_112`, `city_mode_n_112`, `score_113`, `city_113`, `gap_113`, `city_mode_113`, `city_mode_n_113`, `score_114`, `city_114`, `gap_114`, `city_mode_114`, `city_mode_n_114`, `gap_trend_114_112`, `raw_trend_114_112`, `gap_trend_114_113`
