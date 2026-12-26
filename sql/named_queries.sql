-- NFHS-5 India District-Level Healthcare Analytics
-- Named SQL Queries (SQLite)
-- Note: State/region averages are unweighted means across districts (explicitly documented).
-- Note: Queries 02-10 filter WHERE is_duplicate_metric_anomaly = 0 (n = 706 unique district records).

-- [Q01_dataset_audit_summary]
SELECT
    COUNT(*) AS total_raw_rows,
    SUM(CASE WHEN is_duplicate_metric_anomaly = 0 THEN 1 ELSE 0 END) AS unique_metric_districts,
    SUM(CASE WHEN is_duplicate_metric_anomaly = 1 THEN 1 ELSE 0 END) AS flagged_duplicate_rows,
    COUNT(DISTINCT state_ut) AS total_states_uts,
    COUNT(DISTINCT region) AS total_regions,
    SUM(households_surveyed) AS total_households_surveyed,
    SUM(women_interviewed) AS total_women_interviewed,
    SUM(men_interviewed) AS total_men_interviewed,
    ROUND(AVG(data_completeness_pct), 2) AS avg_district_completeness_pct,
    SUM(suppressed_indicator_count) AS total_suppressed_cells,
    SUM(low_sample_indicator_count) AS total_low_sample_cells
FROM districts;

-- [Q02_state_kpi_summary]
SELECT
    state_ut,
    region,
    COUNT(*) AS district_count,
    ROUND(AVG(women_literacy), 2) AS avg_women_literacy,
    ROUND(AVG(institutional_births), 2) AS avg_institutional_births,
    ROUND(AVG(four_or_more_antenatal_visits), 2) AS avg_anc_4plus,
    ROUND(AVG(ifa_100_days), 2) AS avg_ifa_100_days,
    ROUND(AVG(maternal_postnatal_care), 2) AS avg_maternal_postnatal_care,
    ROUND(AVG(children_fully_vaccinated), 2) AS avg_fully_vaccinated,
    ROUND(AVG(child_anaemia), 2) AS avg_child_anaemia,
    ROUND(AVG(women_anaemia_all), 2) AS avg_women_anaemia,
    ROUND(AVG(child_stunting), 2) AS avg_child_stunting,
    ROUND(AVG(child_wasting), 2) AS avg_child_wasting,
    ROUND(AVG(caesarean_births), 2) AS avg_caesarean_births,
    ROUND(AVG(priority_need_index), 2) AS avg_priority_need_index
FROM districts
WHERE is_duplicate_metric_anomaly = 0
GROUP BY state_ut, region
ORDER BY avg_priority_need_index DESC;

-- [Q03_region_kpi_summary]
SELECT
    region,
    COUNT(DISTINCT state_ut) AS states_uts,
    COUNT(*) AS district_count,
    ROUND(AVG(women_literacy), 2) AS avg_women_literacy,
    ROUND(AVG(institutional_births), 2) AS avg_institutional_births,
    ROUND(AVG(four_or_more_antenatal_visits), 2) AS avg_anc_4plus,
    ROUND(AVG(children_fully_vaccinated), 2) AS avg_fully_vaccinated,
    ROUND(AVG(child_anaemia), 2) AS avg_child_anaemia,
    ROUND(AVG(women_anaemia_all), 2) AS avg_women_anaemia,
    ROUND(AVG(child_stunting), 2) AS avg_child_stunting,
    ROUND(AVG(women_overweight_obese_bmi), 2) AS avg_women_overweight,
    ROUND(AVG(women_high_blood_pressure), 2) AS avg_women_high_bp,
    ROUND(AVG(caesarean_births), 2) AS avg_caesarean_births,
    ROUND(AVG(priority_need_index), 2) AS avg_priority_need_index
FROM districts
WHERE is_duplicate_metric_anomaly = 0
GROUP BY region
ORDER BY avg_priority_need_index DESC;

-- [Q04_literacy_band_outcomes]
SELECT
    literacy_band,
    COUNT(*) AS district_count,
    ROUND(AVG(women_literacy), 2) AS avg_women_literacy,
    ROUND(AVG(institutional_births), 2) AS avg_institutional_births,
    ROUND(AVG(four_or_more_antenatal_visits), 2) AS avg_anc_4plus,
    ROUND(AVG(women_married_before_18), 2) AS avg_child_marriage,
    ROUND(AVG(teenage_pregnancy), 2) AS avg_teenage_pregnancy,
    ROUND(AVG(child_stunting), 2) AS avg_child_stunting,
    ROUND(AVG(child_anaemia), 2) AS avg_child_anaemia,
    ROUND(AVG(women_anaemia_all), 2) AS avg_women_anaemia,
    ROUND(AVG(menstrual_hygiene), 2) AS avg_menstrual_hygiene,
    ROUND(AVG(priority_need_index), 2) AS avg_priority_need_index
FROM districts
WHERE is_duplicate_metric_anomaly = 0
GROUP BY literacy_band
ORDER BY avg_women_literacy ASC;

-- [Q05_maternal_care_funnel_by_state]
SELECT
    state_ut,
    region,
    COUNT(*) AS district_count,
    ROUND(AVG(early_antenatal_checkup), 2) AS early_anc,
    ROUND(AVG(four_or_more_antenatal_visits), 2) AS anc_4plus,
    ROUND(AVG(ifa_100_days), 2) AS ifa_100_days,
    ROUND(AVG(institutional_births), 2) AS institutional_births,
    ROUND(AVG(maternal_postnatal_care), 2) AS postnatal_care,
    ROUND(AVG(early_antenatal_checkup) - AVG(four_or_more_antenatal_visits), 2) AS drop_early_to_4plus_pp,
    ROUND(AVG(institutional_births) - AVG(maternal_postnatal_care), 2) AS drop_inst_to_postnatal_pp
FROM districts
WHERE is_duplicate_metric_anomaly = 0
GROUP BY state_ut, region
ORDER BY drop_early_to_4plus_pp DESC;

-- [Q06_csection_public_vs_private]
SELECT
    state_ut,
    region,
    COUNT(*) AS district_count,
    ROUND(AVG(caesarean_births), 2) AS avg_overall_csection,
    ROUND(AVG(public_facility_caesarean), 2) AS avg_public_csection,
    ROUND(AVG(private_facility_caesarean), 2) AS avg_private_csection,
    ROUND(AVG(private_facility_caesarean) - AVG(public_facility_caesarean), 2) AS private_minus_public_pp,
    SUM(CASE WHEN caesarean_births > 15 THEN 1 ELSE 0 END) AS districts_above_15pct_who,
    SUM(CASE WHEN caesarean_births > 30 THEN 1 ELSE 0 END) AS districts_above_30pct
FROM districts
WHERE is_duplicate_metric_anomaly = 0
GROUP BY state_ut, region
ORDER BY avg_overall_csection DESC;

-- [Q07_top_25_critical_priority_districts]
SELECT
    district,
    state_ut,
    region,
    priority_need_index,
    priority_tier,
    women_literacy,
    institutional_births,
    four_or_more_antenatal_visits,
    children_fully_vaccinated,
    child_anaemia,
    women_anaemia_all,
    child_stunting,
    improved_sanitation,
    data_completeness_pct
FROM districts
WHERE is_duplicate_metric_anomaly = 0
  AND priority_need_index IS NOT NULL
ORDER BY priority_need_index DESC
LIMIT 25;

-- [Q08_top_25_best_performing_districts]
SELECT
    district,
    state_ut,
    region,
    priority_need_index,
    priority_tier,
    women_literacy,
    institutional_births,
    four_or_more_antenatal_visits,
    children_fully_vaccinated,
    child_anaemia,
    women_anaemia_all,
    child_stunting,
    improved_sanitation,
    data_completeness_pct
FROM districts
WHERE is_duplicate_metric_anomaly = 0
  AND priority_need_index IS NOT NULL
ORDER BY priority_need_index ASC
LIMIT 25;

-- [Q09_double_burden_states]
SELECT
    state_ut,
    region,
    COUNT(*) AS district_count,
    ROUND(AVG(child_stunting), 2) AS avg_child_stunting,
    ROUND(AVG(child_anaemia), 2) AS avg_child_anaemia,
    ROUND(AVG(women_underweight_bmi), 2) AS avg_women_underweight,
    ROUND(AVG(women_overweight_obese_bmi), 2) AS avg_women_overweight,
    ROUND(AVG(women_high_blood_pressure), 2) AS avg_women_high_bp,
    ROUND(AVG(men_high_blood_pressure), 2) AS avg_men_high_bp,
    ROUND(AVG(women_high_very_high_blood_sugar), 2) AS avg_women_high_sugar,
    ROUND(AVG(men_high_very_high_blood_sugar), 2) AS avg_men_high_sugar,
    CASE
        WHEN AVG(child_stunting) >= 30 AND AVG(women_overweight_obese_bmi) >= 20 THEN 'High Double Burden'
        WHEN AVG(child_stunting) >= 30 THEN 'Undernutrition Dominant'
        WHEN AVG(women_overweight_obese_bmi) >= 25 THEN 'NCD / Overweight Transition'
        ELSE 'Mixed / Lower Burden'
    END AS burden_profile
FROM districts
WHERE is_duplicate_metric_anomaly = 0
GROUP BY state_ut, region
ORDER BY avg_women_overweight DESC;

-- [Q10_priority_tier_distribution]
SELECT
    priority_tier,
    COUNT(*) AS district_count,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM districts WHERE is_duplicate_metric_anomaly = 0), 2) AS share_pct,
    ROUND(AVG(women_literacy), 2) AS avg_women_literacy,
    ROUND(AVG(institutional_births), 2) AS avg_institutional_births,
    ROUND(AVG(child_anaemia), 2) AS avg_child_anaemia,
    ROUND(AVG(women_anaemia_all), 2) AS avg_women_anaemia,
    ROUND(AVG(child_stunting), 2) AS avg_child_stunting,
    ROUND(AVG(improved_sanitation), 2) AS avg_sanitation
FROM districts
WHERE is_duplicate_metric_anomaly = 0
GROUP BY priority_tier
ORDER BY avg_women_literacy ASC;
