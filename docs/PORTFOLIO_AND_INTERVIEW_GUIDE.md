# Portfolio, Deployment & Interview Prep Guide

This guide helps you **publish on GitHub**, **deploy live for free on Streamlit Community Cloud**, **showcase on your Resume & LinkedIn**, and **explain every technical decision confidently in Data Analyst interviews**.

---

## 1. Publish to GitHub (Step-by-Step)

```bash
cd "nfhs5-healthcare-analytics"
git init
git add .
git commit -m "Initial commit: NFHS-5 India District Healthcare Analytics Dashboard (8-step pipeline)"
git branch -M main
git remote add origin https://github.com/<YOUR-USERNAME>/nfhs5-india-healthcare-dashboard.git
git push -u origin main
```

**Tip:** Pin this repository on your GitHub profile and add topics: `python`, `sql`, `sqlite`, `streamlit`, `plotly`, `pandas`, `healthcare-analytics`, `nfhs-5`, `eda`, `data-analyst-portfolio`.

---

## 2. Deploy Live on Streamlit Community Cloud (Free)

1. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
2. Click **New app** → select your repository `nfhs5-india-healthcare-dashboard`.
3. Set **Branch** = `main`, **Main file path** = `app.py`.
4. Click **Deploy!** (Streamlit automatically installs `requirements.txt` and loads `data/processed/nfhs5_clean.csv` & `data/nfhs5_analytics.db`).
5. Copy your live URL and paste it at the top of your `README.md`, Resume, and LinkedIn Featured section!

---

## 3. Resume Bullets (Copy-Paste Ready, ATS-Friendly)

> **NFHS-5 India: District-Level Healthcare Data Analytics Dashboard** | *Python, Pandas, SQLite, SciPy, Plotly, Streamlit* | [GitHub] | [Live App]
> - Engineered a reproducible 8-step analytics pipeline on **707 NFHS-5 district records (36 States/UTs, 107 indicators)**, preserving raw source integrity with **SHA-256 manifests** and flagging **4,132 suppressed (`*`)** and **5,067 low-sample `(...)`** cells plus 1 exact cross-state duplicate anomaly (`Chandel`, Manipur vs. Mizoram).
> - Modeled cleaned records in **SQLite** with 10 named analytical queries and independently verified **14/14 checks** in Python/SciPy (max state-mean diff ≤ `0.005`), identifying severe anaemia in **95.0%** of districts (WHO ≥40%), a **−25.4 pp** maternal care drop-off to IFA 100+ days, and a **+31.5 pp** private-over-public C-section gap.
> - Built and deployed a **6-page interactive Streamlit + Plotly dashboard** featuring global filters, a composite **Priority Need Index (0–100)**, a live 2-indicator correlation lab (`r`, `ρ`, `R²`, `p-value`), and a read-only SQL workbench for public health prioritization.

---

## 4. LinkedIn Post Template

> 🏥 I just completed my end-to-end Data Analyst portfolio project: **NFHS-5 India — District-Level Healthcare Data Analytics Dashboard**!
>
> Instead of stopping at a few charts, I followed a repeatable 8-step analytical workflow across **706 unique districts (707 raw records), 36 States/UTs, and 107 indicators**:
> ✅ Raw data audit & SHA-256 manifest
> ✅ Preserved NFHS-5 reliability coding (`*` suppressed & `(...)` low-sample estimates)
> ✅ Caught a real data anomaly (`Chandel` duplicated across Manipur & Mizoram)
> ✅ 10 named SQLite queries cross-verified 14/14 against Python/SciPy
> ✅ Interactive 6-page Streamlit + Plotly dashboard (clean White / Navy / Teal design)
>
> **3 insights that stood out:**
> 1️⃣ **95% of districts (671/706)** exceed the WHO 40% Severe threshold for child anaemia — and women's & child anaemia move tightly together (`r = +0.65`).
> 2️⃣ Getting women into facilities isn't the only hurdle: Early ANC starts at **71.8%** and institutional births reach **88.7%**, yet **IFA 100+ days drops to 46.4%** (−25.4 pp).
> 3️⃣ Private-facility C-sections average **49.5%** vs. **17.3%** in public facilities (**+31.5 pp** paired gap across 556 districts).
>
> *Methodological caveat:* District averages are unweighted means across districts, and district-level correlations are ecological associations — not causal proof.
>
> 🔗 Live Dashboard: [link]
> 💻 GitHub Repo: [link]
>
> #DataAnalytics #HealthcareAnalytics #Python #SQL #Streamlit #Plotly #PortfolioProject #NFHS5 #PublicHealth

---

## 5. Trending Portfolio Ideas to Stand Out (Next Upgrades)

1. **Interactive India Choropleth Map** using district GeoJSON (Leaflet / Plotly `choropleth_mapbox`) showing Priority Need Tier hotspots.
2. **State-vs-State Head-to-Head Comparator** allowing a user to pick any two states (e.g., Bihar vs. Kerala) for a radar chart of 6 policy pillars.
3. **K-Means / Hierarchical Clustering Page** to group districts into data-driven "health archetypes" (e.g., *High-Anaemia Rural*, *NCD-Transition Metro*, *Balanced High-Access*).
4. **NHM Budget Allocation Simulator** ("What-if" sliders showing how shifting outreach to Critical Priority districts changes average gaps).
5. **Automated GitHub Actions CI** running `02 → 07` pipeline checks on every push to verify 14/14 SQL↔Python agreement.

---

## 6. Data Analyst Interview Q&A (Plain English!)

**Q1: Why did you keep `is_duplicate_metric_anomaly = 1` instead of just dropping Row 405?**  
*Answer:* "In real-world analytics, silently deleting rows destroys auditability. During Step 02 validation, I hashed/compared metric vectors and caught that Row 405 (`Chandel, Mizoram`) had identical values across all 107 indicators as Row 393 (`Chandel, Manipur`). I preserved the raw file untouched, flagged Row 405 in the cleaned table, defaulted analytical queries and dashboard KPIs to `n = 706` unique districts, and added a toggle in the dashboard so stakeholders can inspect sensitivity."

**Q2: How did you handle NFHS-5's `*` and `(value)` symbols?**  
*Answer:* "In NFHS-5, `*` means fewer than 25 unweighted cases (suppressed) and `(value)` means 25–49 unweighted cases (lower precision). Simply replacing them with `0` would severely distort averages! I converted `*` to `NULL/NaN`, extracted the numeric value from `(value)`, and logged all `9,199` flagged cells in a separate long-format table `nfhs5_reliability_flags.csv` so I could run sensitivity checks excluding low-sample estimates."

**Q3: Why is Spearman `ρ` (`+0.403`) noticeably higher than Pearson `r` (`+0.283`) for Women's Literacy vs. Institutional Births?**  
*Answer:* "Because institutional births cluster tightly near a **ceiling of 95–100%** across many districts. Pearson `r` measures strictly *linear* correlation and gets flattened by ceiling effects and outliers. Spearman `ρ` measures *monotonic rank-order* correlation, which captures the true relationship much better when one variable hits a natural upper bound."

**Q4: Why do you say 'unweighted district mean' instead of 'India average'?**  
*Answer:* "A small district in Arunachal Pradesh and a massive district in Uttar Pradesh each count as 1 row in this dataset. Without district population weights, averaging rows gives the **average district**, not the **population-weighted national average**. Flagging that explicitly protects stakeholders from misinterpreting the KPIs."

**Q5: Can we conclude from `r = +0.645` that mothers' anaemia *causes* children's anaemia?**  
*Answer:* "No — two reasons: (1) correlation does not prove causation, and (2) this is **district-level ecological data**, so assuming district averages apply directly to every individual mother-child pair risks the **ecological fallacy**. However, it is strong evidence that shared household factors (diet, iron intake, sanitation, poverty) cluster geographically, justifying joint mother-child nutrition programs and further household-level testing."

**Q6: How did you verify that your dashboard numbers match your SQL analysis?**  
*Answer:* "I built an automated verification script (`src/05_verify_and_eda.py`) that loads the cleaned CSV independently in Pandas, recomputes row counts, survey totals, reliability counts, and every state mean, and checks them against SQLite query exports from `data/nfhs5_analytics.db`. All **14/14 checks passed** with a maximum rounding difference of `0.005`."
