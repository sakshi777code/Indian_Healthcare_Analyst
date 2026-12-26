# NFHS-5 India: District-Level Healthcare Data Analytics Dashboard

An end-to-end, reproducible **Data Analyst portfolio project** analyzing India's **National Family Health Survey (NFHS-5, 2019–21)** district-level dataset (`707` raw records / `706` unique district records, `36` States/UTs, `107` healthcare indicators) following an **8-step analytical workflow** — from raw data validation and SQLite analytics to independent Python verification, SHA-256 evidence manifests, and an interactive multi-page **Streamlit + Plotly** dashboard.

![Design Theme](https://img.shields.io/badge/Theme-White%20%7C%20Navy%20%7C%20Teal-008B8B)
![Python](https://img.shields.io/badge/Python-3.10%2B-0B2545)
![SQLite](https://img.shields.io/badge/SQL-SQLite3-008B8B)
![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit%20%2B%20Plotly-0B2545)
![Checks](https://img.shields.io/badge/SQL%20%E2%86%94%20Python%20Checks-14%2F14%20Passed-2E7D32)

---

## Project Architecture (8-Step Workflow)

| Step | Stage | Deliverable |
|---|---|---|
| **01** | Define Business Problem | [`docs/01_business_problem.md`](docs/01_business_problem.md) |
| **02** | Inspect & Validate Source Data | [`src/02_inspect_validate.py`](src/02_inspect_validate.py) → [`reports/validation/source_validation_report.md`](reports/validation/source_validation_report.md) |
| **03** | Clean & Transform (Raw Preserved) | [`src/03_clean_transform.py`](src/03_clean_transform.py) → `data/processed/nfhs5_clean.csv` + `nfhs5_reliability_flags.csv` |
| **04** | Execute SQL Analysis | [`sql/named_queries.sql`](sql/named_queries.sql) + [`src/04_sql_analysis.py`](src/04_sql_analysis.py) → `data/nfhs5_analytics.db` + `outputs/sql_results/*.csv` |
| **05** | Verify with Python & EDA | [`src/05_verify_and_eda.py`](src/05_verify_and_eda.py) → `reports/validation/python_verification_report.json` + 8 PNGs |
| **06** | Interpret Results | [`reports/06_08_analytical_report.md`](reports/06_08_analytical_report.md) |
| **07** | Generate Reporting Evidence | [`reports/nfhs5_offline_report.html`](reports/nfhs5_offline_report.html) + [`reports/SHA256SUMS.txt`](reports/SHA256SUMS.txt) |
| **08** | Communicate Recommendations | Multi-page Streamlit Dashboard (`app.py`, `pages/`) + [`docs/PORTFOLIO_AND_INTERVIEW_GUIDE.md`](docs/PORTFOLIO_AND_INTERVIEW_GUIDE.md) |

---

## Key Verified Findings (`n = 706` unique districts)

1. **Women's Literacy & Maternal Care:** Higher literacy tracks higher institutional births (`r = +0.283`, Spearman `ρ = +0.403` due to ceiling effect near 95–100%), lower child marriage (`r = -0.607`), and lower child stunting (`r = -0.548`).
2. **Severe Intergenerational Anaemia:** `671/706` districts (**95.0%**) exceed the WHO 40% Severe threshold for child anaemia, and `633/706` (**89.7%**) exceed 40% for women's anaemia (`r = +0.645`, `p = 2.75e-84`).
3. **Maternal Care Drop-off:** While early ANC averages **71.8%** and institutional births reach **88.7%**, **IFA 100+ days averages only 46.4%** (−25.4 pp drop from early ANC).
4. **Public vs. Private C-Section Divide:** Private facilities average **49.5%** C-sections vs. **17.3%** in public facilities (paired gap: **+31.5 pp** across 556 districts); **237 districts (42.6%)** exceed 50% in private facilities.
5. **WASH & Nutrition:** Improved sanitation strongly correlates with lower child stunting (`r = -0.507`, `p = 2.37e-47`).
6. **Double Burden & NCD Transition:** Women's overweight/obesity tracks higher hypertension (`r = +0.567`) and elevated blood sugar (`r = +0.616`), with 10+ years of schooling tracking overweight BMI (`r = +0.701`).
7. **Data Integrity Catch:** Identified and flagged `4,132` suppressed (`*`) cells, `5,067` low-sample `(...)` cells, state typos (`Maharastra` → `Maharashtra`, `' Lakshadweep '` whitespace), and **1 exact duplicate metric-vector anomaly** (`Row 405: Chandel, Mizoram` duplicating `Row 393: Chandel, Manipur`).

---

## Dashboard Pages (Clean White / Navy / Teal)

- **Executive Overview (`app.py`):** KPI cards, regional comparisons, Priority Need Tier breakdown, Top 10 highest-need & top-performing districts, downloadable CSV.
- **State Comparisons (`pages/1_State_Comparisons.py`):** Ranked state bar chart vs. national mean, regional boxplots, downloadable summary.
- **District Explorer (`pages/2_District_Explorer.py`):** Dynamic 2-indicator Correlation Lab (live `r`, `ρ`, `R²`, `p-value`, OLS trendline) + single-district scorecard vs. State & India means.
- **Maternal Care & C-Section (`pages/3_Maternal_and_CSection.py`):** Maternal care continuum funnel + Public vs. Private C-section dumbbell chart benchmarked against WHO 15% ref.
- **Anaemia & Double Burden (`pages/4_Anaemia_and_Double_Burden.py`):** Women vs. child anaemia scatter, Double Burden matrix, regional NCD risk comparison.
- **Data Quality & SQL (`pages/5_Data_Quality_and_Methodology.py`):** NFHS-5 reliability audit, duplicate anomaly documentation, 14/14 SQL↔Python checks, and live read-only SQLite workbench.

---

## Quick Start (Local)

```bash
pip install -r requirements.txt
streamlit run app.py
```

To reproduce the entire pipeline from raw CSV:

```bash
python src/02_inspect_validate.py
python src/03_clean_transform.py
python src/04_sql_analysis.py
python src/05_verify_and_eda.py
python src/07_generate_reports_and_manifest.py
```

---

## Limitations

- All national, regional, and state summaries are **unweighted means across districts** (not population-weighted state totals).
- District-level correlations reflect **ecological associations**, not individual-level causation (ecological fallacy).
- NFHS-5 fieldwork (2019–21) spanned COVID-19 disruptions.
