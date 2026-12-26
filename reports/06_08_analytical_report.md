# NFHS-5 India District-Level Healthcare Analytics — Steps 06, 07 & 08

**Generated:** 2026-12-25 19:32 UTC  
**Analytical Sample:** `n = 706` unique district records (`707` raw rows; Row `405: Chandel, Mizoram` flagged as duplicate of Row `393: Chandel, Manipur`) · `36` States/UTs · `107` indicators  
**SQL ↔ Python Verification:** `PASSED` (14/14 checks)

---

## 06 — Interpret the Results (7 Evidence-Based Insights)

> **Reminder:** All national/state/regional averages are **unweighted means across districts**. District-level correlations represent ecological associations, **not** individual-level causation.

### Insight 1 — Women's Literacy Strongly Tracks Safer Maternal Care & Lower Child Marriage
- **Observed Evidence:** Across `n = 706` districts, women's literacy averages **74.32%** (median **75.1%**, IQR **16.88 pp**, range **38.6%–99.7%**).
- Literacy correlates positively with **institutional births** (`r = +0.283`, 95% CI `[+0.214, +0.349]`, `R² = 0.080`, `ρ = +0.403`, `p = 1.84e-14`) and **4+ ANC visits** (`r = +0.389`, `p = 6.55e-27`).
- Literacy correlates negatively with **child marriage (<18)** (`r = -0.607`) and **child stunting** (`r = -0.548`).
- **Band Gap:** Comparing Low-literacy (`<60%`, `96` districts) vs. Very High-literacy (`85%+`, `147` districts): institutional births jump from **81.77% → 91.54%**, child marriage drops **33.71% → 10.59%**, and child stunting falls **41.93% → 27.52%**.
- **Competing Explanations:** Higher-literacy districts are often wealthier, more urbanized, and have denser health infrastructure. Literacy alone may act alongside income and hospital access.

### Insight 2 — Severe Intergenerational Anaemia Is Nearly Universal
- **Observed Evidence:** **671** districts (**95.04%**) exceed the **WHO 40% Severe Public Health threshold** for child anaemia (mean **65.85%**), and **633** districts (**89.66%**) exceed 40% for women's anaemia (mean **55.99%**).
- Women's anaemia and child anaemia strongly co-move (`r = +0.645`, 95% CI `[+0.600, +0.686]`, `R² = 0.416`, `ρ = +0.563`, `p = 2.75e-84`).
- **Sensitivity Check:** Excluding low-sample `(25–49 cases)` anaemia estimates keeps the relationship strong (`r = +0.645`, `n = 706`).

### Insight 3 — Major Drop-Off in the Maternal Care Continuum Occurs at Sustained Care (IFA & 4+ ANC)
- **Observed Evidence (Unweighted District Means):**
  - Early ANC Checkup (1st trimester): **71.81%**
  - 4+ Antenatal Visits: **60.49%** (drop of **11.3 pp**)
  - IFA Tablets 100+ Days: **46.39%** (drop of **25.4 pp** from early ANC!)
  - Institutional Births: **88.72%**
  - Maternal Postnatal Care (within 2 days): **79.02%**
- **Interpretation:** India has largely succeeded in getting women to initiate ANC and deliver in facilities, but **sustained iron supplementation (IFA 100+ days) and repeat ANC visits** remain the weakest link — directly reinforcing maternal/child anaemia.

### Insight 4 — Stark Public vs. Private Facility C-Section Divide
- **Observed Evidence:** **428** districts (**60.62%**) exceed the WHO 15% upper reference for overall C-sections, and **186** districts (**26.35%**) exceed 30%.
- **Public vs. Private Gap:** Public-facility C-sections average **17.28%** vs. **49.52%** in private facilities (paired mean gap: **+31.53 pp** across `556` districts). **237** districts (**42.63%** of reporting districts) exceed **50% C-sections in private facilities**.
- **Competing Explanations:** Referral bias (complicated cases routed to private or tertiary hospitals), financial/fee-for-service incentives, defensive medicine, and maternal preference can all contribute; district aggregates cannot separate medically indicated vs. elective procedures.

### Insight 5 — Sanitation & WASH Strongly Relate to Lower Child Stunting
- **Observed Evidence:** District improved sanitation correlates negatively with child stunting (`r = -0.507`, 95% CI `[-0.560, -0.450]`, `p = 2.37e-47`). Child stunting averages **33.51%** nationwide (range **13.2%–60.6%**).

### Insight 6 — India's Emerging Double Burden of Malnutrition & NCDs
- **Observed Evidence:** While child undernutrition persists (stunting mean **33.51%**), women's overweight/obesity already averages **23.06%**, women's high BP averages **21.41%**, and men's high BP averages **24.76%**.
- Districts with higher women's overweight/obesity also show higher women's high BP (`r = +0.567`, `p = 3.11e-61`).

### Insight 7 — Concentration of Priority Need & Data Quality Transparency
- **Observed Evidence (Priority Need Index, 0 = best / 100 = most urgent):**
  - Highest-need States/UTs (by district mean): **Bihar** (56.58), **Jharkhand** (52.94), **Nagaland** (51.6), **Assam** (49.61), **Meghalaya** (48.3).
  - Lowest-need / Top-performing States/UTs: **Lakshadweep** (18.9), **Kerala** (20.03), **Goa** (21.67), **Tamil Nadu** (24.62), **Andaman & Nicobar Islands** (24.98).
- **Data Quality Audit:** `4,132` cells (`5.46%`) are suppressed (`*`, <25 cases), `5,067` (`6.7%`) are low-sample `(25–49 cases)`, and **1 duplicate metric-vector anomaly** (`Chandel, Mizoram` duplicating `Chandel, Manipur`) was caught and flagged rather than silently dropped.

---

## 07 — Reporting Evidence Inventory

- **Raw preserved source:** `data/raw/nfhs5_raw.csv` (SHA-256 verified untouched)
- **Cleaned analytical table:** `data/processed/nfhs5_clean.csv` (`707` rows × `122` cols)
- **Reliability flag audit table:** `data/processed/nfhs5_reliability_flags.csv` (`9,199` flagged cells)
- **SQLite database:** `data/nfhs5_analytics.db` (`districts` + `reliability_flags` tables)
- **Named SQL exports:** `outputs/sql_results/Q01..Q10*.csv`
- **EDA charts (8 PNGs):** `reports/figures/01..08*.png`
- **Validation logs:** `reports/validation/source_validation_report.{json,md}` and `python_verification_report.json`
- **Cryptographic manifest:** `reports/sha256_manifest.json` and `reports/SHA256SUMS.txt`

---

## 08 — Recommendations (Observed Evidence vs. Hypotheses to Test)

| Priority Action | Evidence Basis (Observed in NFHS-5) | Hypothesis Requiring Further Testing |
|---|---|---|
| **1. Target Critical-Priority Districts First** | Top-need districts cluster heavily in specific states with simultaneous gaps in anaemia, stunting, 4+ ANC, and institutional delivery. | Ring-fenced district micro-planning and mobile outreach will yield higher marginal health gains per rupee than uniform state-wide allocation. |
| **2. Close the ANC → IFA 100+ Days Gap** | Mean drop from Early ANC (**71.81%**) to IFA 100+ days (**46.39%**) is **25.4 pp**. | Behavioral nudges, side-effect counseling, and SMS/ASHA follow-ups will raise 100+ day IFA adherence and reduce anaemia. |
| **3. Bundle Maternal & Child Anaemia Programs** | Women's & child anaemia correlate at `r = +0.65` across `706` districts. | Household-level iron-folic nutrition interventions targeting mother–child pairs together will outperform siloed programs. |
| **4. Audit High Private-Sector C-Section Districts** | Private-facility C-sections average **49.52%** vs. **17.28%** public; **237** districts exceed 50%. | Clinical audit using Robson Ten-Group Classification + mandatory reporting can distinguish true obstetric referrals from non-indicated procedures. |
| **5. Pair WASH & Nutrition in Stunting Hotspots** | Sanitation strongly correlates with lower stunting (`r = -0.51`). | Sustained sanitation usage (not just toilet construction) combined with complementary feeding improves linear child growth. |
| **6. Dual-Track NCD Screening in Transition States** | Higher overweight BMI tracks elevated hypertension (`r = +0.57`). | Integrating BP/blood-sugar screening into primary health centres (HWCs) can catch undiagnosed NCDs early in high-transition states. |
