# 02 — Source Data Inspection & Validation Report

- **Source file:** `data/raw/nfhs5_raw.csv`
- **SHA-256:** `B6C7495304C78E8EDA6A66702C98EE4916A607B98E5426C601D1F4AA2EDD39E7`
- **Rows:** `707` districts
- **Columns:** `110` total (`1` unnamed index + `2` identifiers + `107` healthcare indicators)
- **Unique States/UTs (after trimming whitespace):** `36`
- **Composite key `(state_ut, district)` duplicates:** `0`
- **Identical metric-vector row groups (data anomaly check):** `1`
- **Indicator cells audited:** `75,649`
  - Suppressed (`*`, <25 unweighted cases): `4,132` (5.46%)
  - Low-sample (`(value)`, 25–49 unweighted cases): `5,067` (6.7%)
  - Blank cells: `0`
  - Unexpected non-numeric tokens: `0`
- **Percentage indicators outside [0, 100]:** `0`

## Data Quality Anomalies Found

1. **Leading/trailing whitespace in `state_ut`:** `[' Lakshadweep ']`
2. **Leading/trailing whitespace in `district`:** `705` district values have trailing/leading spaces.
3. **Spelling variation in `state_ut`:** Check `Maharastra` vs `Maharashtra` (and exact NFHS-5 source labels).
4. **Same district name appearing in multiple states (8 names):** `Aurangabad (2), Balrampur (2), Bijapur (2), Bilaspur (2), Chandel (2), Hamirpur (2), Pratapgarh (2), Raigarh (2)` — mostly genuine homonymous districts (e.g., Aurangabad in Bihar & Maharashtra; Hamirpur in HP & UP; Bilaspur in Chhattisgarh & HP; Pratapgarh in Rajasthan & UP; Bijapur in Chhattisgarh & Karnataka; Balrampur in Chhattisgarh & UP; Raigarh in Chhattisgarh & Maharashtra).
5. **Identical Metric Vector Groups (Critical Data Integrity Finding!):**
   - `row 393: Chandel (Manipur)` **vs.** `row 405: Chandel (Mizoram)`

## Top 15 Indicators with Suppressed Values (`*`)

| Indicator | Suppressed (`*`) | Missing % | Low-Sample `(...)` | Min | Max |
|---|---:|---:|---:|---:|---:|
| `non_breastfed_child_adequate_diet` | 644 | 91.09% | 59 | 0.0 | 41.3 |
| `complementary_feeding` | 643 | 90.95% | 62 | 7.9 | 85.2 |
| `diarrhoea_ors_treatment` | 493 | 69.73% | 162 | 18.8 | 95.9 |
| `diarrhoea_zinc_treatment` | 493 | 69.73% | 162 | 4.2 | 70.4 |
| `diarrhoea_treatment_health_facility` | 493 | 69.73% | 162 | 27.4 | 95.3 |
| `newborn_home_birth_checkup` | 423 | 59.83% | 141 | 0.0 | 29.0 |
| `exclusive_breastfeeding` | 262 | 37.06% | 347 | 22.3 | 94.0 |
| `ari_treatment_health_facility` | 224 | 31.68% | 264 | 13.8 | 97.3 |
| `private_facility_caesarean` | 150 | 21.22% | 122 | 6.3 | 94.2 |
| `pregnant_women_anaemia` | 134 | 18.95% | 422 | 2.0 | 87.6 |
| `children_fully_vaccinated_card_only` | 22 | 3.11% | 323 | 45.0 | 100.0 |
| `vaccination_public_facility` | 16 | 2.26% | 252 | 67.1 | 100.0 |
| `vaccination_private_facility` | 16 | 2.26% | 252 | 0.0 | 32.9 |
| `children_fully_vaccinated` | 13 | 1.84% | 232 | 38.3 | 100.0 |
| `bcg_vaccination` | 13 | 1.84% | 232 | 65.9 | 100.0 |

## Top 10 Indicators with Low-Sample Estimates `(25–49 cases)`

| Indicator | Low-Sample `(...)` | Low-Sample % | Suppressed (`*`) | Min | Max |
|---|---:|---:|---:|---:|---:|
| `pregnant_women_anaemia` | 422 | 59.69% | 134 | 2.0 | 87.6 |
| `exclusive_breastfeeding` | 347 | 49.08% | 262 | 22.3 | 94.0 |
| `children_fully_vaccinated_card_only` | 323 | 45.69% | 22 | 45.0 | 100.0 |
| `ari_treatment_health_facility` | 264 | 37.34% | 224 | 13.8 | 97.3 |
| `vaccination_public_facility` | 252 | 35.64% | 16 | 67.1 | 100.0 |
| `vaccination_private_facility` | 252 | 35.64% | 16 | 0.0 | 32.9 |
| `children_fully_vaccinated` | 232 | 32.81% | 13 | 38.3 | 100.0 |
| `bcg_vaccination` | 232 | 32.81% | 13 | 65.9 | 100.0 |
| `polio_three_doses` | 232 | 32.81% | 13 | 47.6 | 100.0 |
| `penta_dpt_three_doses` | 232 | 32.81% | 13 | 53.3 | 100.0 |
