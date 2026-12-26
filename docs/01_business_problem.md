# 01 — Define the Business Problem

**Project Title:** NFHS-5 India: District-Level Healthcare Data Analytics Dashboard  
**Data Source:** National Family Health Survey — Round 5 (NFHS-5, 2019–21), District-Level Factsheets (India)  
**Target Audience:** State & District Public Health Officers (NHM), Policy Analysts, NGOs, Healthcare Researchers, and Data Analyst Interviewers  

---

## 1. Decision to Support
Public health planners under India's **National Health Mission (NHM)** and state health departments have finite budgets and workforce capacity. Rather than spreading interventions uniformly across all ~707 districts, they must decide:

> **Which districts and States/UTs require targeted, high-priority healthcare interventions across maternal care, anaemia/nutrition, child immunization, and non-communicable diseases (NCDs)—and which modifiable factors (e.g., women's literacy, sanitation, ANC visits) show the strongest empirical association with better outcomes?**

## 2. Analytical Questions
1. **Literacy & Maternal Care:** How strongly is women's literacy associated with institutional births and 4+ antenatal care (ANC) visits across Indian districts?
2. **Intergenerational Anaemia Burden:** To what extent do districts with high women's anaemia also experience high child anaemia?
3. **Maternal Care Funnel:** Where do the biggest drop-offs occur between early ANC registration, 4+ ANC visits, IFA (100+ days) consumption, institutional delivery, and postnatal care?
4. **Private vs. Public C-Section Divide:** Which districts and States/UTs exhibit unusually high Caesarean delivery rates—especially in private facilities—relative to clinical benchmarks (WHO 10–15% reference range)?
5. **Child Malnutrition & Double Burden:** How do stunting, wasting, and underweight cluster geographically, and which states show the emerging "double burden" (persistent child undernutrition alongside rising adult overweight/hypertension/blood sugar)?
6. **Composite District Prioritization:** When combining key health indicators into a transparent **District Healthcare Priority Index**, which districts rank in the highest-need tier vs. top-performing tier?
7. **Data Reliability & Transparency:** How much of the dataset relies on small-sample estimates `(25–49 unweighted cases)` or suppressed values `* (<25 unweighted cases)`, and how does excluding or flagging them affect interpretation?

## 3. Required KPIs
| KPI Category | Indicator(s) | Unit | Interpretation Direction |
|---|---|---|---|
| **Maternal Care** | `institutional_births`, `four_or_more_antenatal_visits`, `early_antenatal_checkup`, `ifa_100_days`, `maternal_postnatal_care`, `skilled_birth_attendance` | % | Higher is better |
| **Women's Empowerment** | `women_literacy`, `women_10_years_schooling`, `women_married_before_18`, `teenage_pregnancy`, `menstrual_hygiene` | % | Mixed (literacy/schooling/hygiene higher is better; early marriage/teen pregnancy lower is better) |
| **Nutrition & Anaemia** | `child_anaemia`, `women_anaemia_all`, `pregnant_women_anaemia`, `child_stunting`, `child_wasting`, `child_underweight`, `women_underweight_bmi`, `women_overweight_obese_bmi` | % | Lower is better (undernutrition/anaemia) |
| **Child Immunization** | `children_fully_vaccinated`, `bcg_vaccination`, `polio_three_doses`, `penta_dpt_three_doses`, `measles_first_dose` | % | Higher is better |
| **Surgical Delivery** | `caesarean_births`, `public_facility_caesarean`, `private_facility_caesarean` | % | Benchmark against WHO 10–15% reference |
| **NCD Risk Factors** | `women_high_blood_pressure`, `men_high_blood_pressure`, `women_high_very_high_blood_sugar`, `men_high_very_high_blood_sugar`, `women_tobacco_use`, `men_tobacco_use` | % | Lower is better |
| **Survey Context** | `households_surveyed`, `women_interviewed`, `men_interviewed`, `health_insurance_coverage`, `improved_sanitation`, `clean_cooking_fuel` | count / % | Contextual & WASH enablers |

## 4. Constraints & Limitations Affecting Interpretation
- **Ecological Fallacy:** Each row represents a **district-level aggregate**, not an individual woman or child. District correlations (e.g., literacy vs. institutional births) cannot be assumed to hold identically for every individual within a district.
- **Correlation ≠ Causation:** Observational survey indicators cannot prove causal mechanisms (confounders such as income, road connectivity, hospital density, and state-level health schemes may explain observed associations).
- **Survey Reliability Notation (NFHS-5):**
  - `*` means the indicator is **not shown** because it is based on fewer than 25 unweighted cases.
  - `(value)` (parentheses) means the figure is based on **25–49 unweighted cases** and carries higher sampling uncertainty.
- **Unweighted District Averages:** State averages computed directly from district rows are **unweighted means of districts** (not population-weighted state averages), because district populations vary enormously. We explicitly label this in SQL, Python, and dashboard views!
- **Survey Timing (2019–21):** NFHS-5 fieldwork occurred in two phases spanning the COVID-19 pandemic; indicators such as immunization, antenatal visits, and facility births may reflect localized disruptions.
- **Known Source Quirks:** We will formally audit spelling variations, whitespace, and any duplicate district rows in Step 02 without mutating the original source file.
