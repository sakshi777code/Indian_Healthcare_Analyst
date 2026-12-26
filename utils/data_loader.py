"""Shared data loading, theming, and sidebar filter helpers for the NFHS-5 Streamlit Dashboard."""
import json
import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
CLEAN_CSV = BASE_DIR / "data" / "processed" / "nfhs5_clean.csv"
FLAGS_CSV = BASE_DIR / "data" / "processed" / "nfhs5_reliability_flags.csv"
DB_PATH = BASE_DIR / "data" / "nfhs5_analytics.db"
VAL_JSON = BASE_DIR / "reports" / "validation" / "source_validation_report.json"
PY_VER_JSON = BASE_DIR / "reports" / "validation" / "python_verification_report.json"

# Clean White / Navy / Teal Palette
NAVY = "#0B2545"
NAVY_LIGHT = "#1D4E89"
TEAL = "#008B8B"
TEAL_LIGHT = "#36B5B0"
CORAL = "#D9534F"
AMBER = "#E09F3E"
SLATE = "#64748B"
BG_CARD = "#F8FAFC"
BORDER = "#E2E8F0"

REGION_COLORS = {
    "South": TEAL,
    "North": NAVY,
    "West": "#3B82F6",
    "Central": AMBER,
    "East": CORAL,
    "Northeast": "#7C3AED",
    "Islands": SLATE,
}

INDICATOR_LABELS = {
    "women_literacy": "Women's Literacy (%)",
    "women_10_years_schooling": "Women 10+ Years Schooling (%)",
    "women_married_before_18": "Women Married Before 18 (%)",
    "teenage_pregnancy": "Teenage Pregnancy (%)",
    "menstrual_hygiene": "Menstrual Hygiene (%)",
    "early_antenatal_checkup": "Early ANC Checkup — 1st Trimester (%)",
    "four_or_more_antenatal_visits": "4+ Antenatal Visits (%)",
    "ifa_100_days": "IFA Consumed 100+ Days (%)",
    "ifa_180_days": "IFA Consumed 180+ Days (%)",
    "institutional_births": "Institutional Births (%)",
    "public_facility_births": "Public Facility Births (%)",
    "skilled_birth_attendance": "Skilled Birth Attendance (%)",
    "maternal_postnatal_care": "Maternal Postnatal Care (%)",
    "caesarean_births": "Caesarean Births — Overall (%)",
    "public_facility_caesarean": "Public Facility C-Section (%)",
    "private_facility_caesarean": "Private Facility C-Section (%)",
    "children_fully_vaccinated": "Children Fully Vaccinated (%)",
    "bcg_vaccination": "BCG Vaccination (%)",
    "polio_three_doses": "Polio 3 Doses (%)",
    "penta_dpt_three_doses": "Penta/DPT 3 Doses (%)",
    "measles_first_dose": "Measles 1st Dose (%)",
    "child_anaemia": "Child Anaemia 6–59 mo (%)",
    "women_anaemia_all": "Women's Anaemia 15–49 (%)",
    "pregnant_women_anaemia": "Pregnant Women Anaemia (%)",
    "child_stunting": "Child Stunting (%)",
    "child_wasting": "Child Wasting (%)",
    "child_underweight": "Child Underweight (%)",
    "women_underweight_bmi": "Women Underweight BMI (%)",
    "women_overweight_obese_bmi": "Women Overweight/Obese BMI (%)",
    "women_high_blood_pressure": "Women High Blood Pressure (%)",
    "men_high_blood_pressure": "Men High Blood Pressure (%)",
    "women_high_very_high_blood_sugar": "Women High/Very High Blood Sugar (%)",
    "men_high_very_high_blood_sugar": "Men High/Very High Blood Sugar (%)",
    "women_tobacco_use": "Women Tobacco Use (%)",
    "men_tobacco_use": "Men Tobacco Use (%)",
    "improved_sanitation": "Improved Sanitation (%)",
    "improved_drinking_water": "Improved Drinking Water (%)",
    "clean_cooking_fuel": "Clean Cooking Fuel (%)",
    "health_insurance_coverage": "Health Insurance Coverage (%)",
    "priority_need_index": "Priority Need Index (0–100)",
    "csection_private_public_gap_pp": "C-Section Private−Public Gap (pp)",
    "anc_early_to_4plus_drop_pp": "ANC Early → 4+ Drop-off (pp)",
    "inst_to_postnatal_drop_pp": "Inst. Birth → Postnatal Drop-off (pp)",
    "data_completeness_pct": "Data Completeness (%)",
}


def pretty_label(col: str) -> str:
    return INDICATOR_LABELS.get(col, col.replace("_", " ").title())


def inject_custom_css():
    st.markdown(
        f"""
        <style>
        .main .block-container {{
            padding-top: 1.4rem;
            padding-bottom: 2.5rem;
            max-width: 1320px;
        }}
        h1, h2, h3 {{
            color: {NAVY};
            font-weight: 700;
        }}
        .hero-banner {{
            background: linear-gradient(120deg, {NAVY} 0%, {NAVY_LIGHT} 65%, {TEAL} 100%);
            color: #FFFFFF;
            padding: 1.4rem 1.8rem;
            border-radius: 12px;
            margin-bottom: 1.2rem;
            box-shadow: 0 4px 14px rgba(11, 37, 69, 0.12);
        }}
        .hero-banner h1 {{
            color: #FFFFFF !important;
            margin: 0 0 0.25rem 0;
            font-size: 1.65rem;
        }}
        .hero-banner p {{
            color: #E2E8F0;
            margin: 0;
            font-size: 0.95rem;
        }}
        .kpi-card {{
            background: {BG_CARD};
            border: 1px solid {BORDER};
            border-top: 4px solid {TEAL};
            border-radius: 10px;
            padding: 0.85rem 1rem;
            height: 100%;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        }}
        .kpi-card.alert {{
            border-top-color: {CORAL};
        }}
        .kpi-card.navy {{
            border-top-color: {NAVY};
        }}
        .kpi-label {{
            font-size: 0.78rem;
            font-weight: 600;
            color: {SLATE};
            text-transform: uppercase;
            letter-spacing: 0.03em;
            margin-bottom: 0.25rem;
        }}
        .kpi-value {{
            font-size: 1.55rem;
            font-weight: 700;
            color: {NAVY};
            line-height: 1.15;
        }}
        .kpi-sub {{
            font-size: 0.75rem;
            color: {SLATE};
            margin-top: 0.2rem;
        }}
        .note-box {{
            background: #F0FDFA;
            border-left: 4px solid {TEAL};
            padding: 0.75rem 1rem;
            border-radius: 6px;
            font-size: 0.88rem;
            color: {NAVY};
            margin: 0.6rem 0 1rem 0;
        }}
        .warn-box {{
            background: #FEF2F2;
            border-left: 4px solid {CORAL};
            padding: 0.75rem 1rem;
            border-radius: 6px;
            font-size: 0.88rem;
            color: {NAVY};
            margin: 0.6rem 0 1rem 0;
        }}
        section[data-testid="stSidebar"] {{
            background-color: #F4F7FA;
            border-right: 1px solid {BORDER};
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str, sub: str = "", variant: str = "teal"):
    cls = "kpi-card" if variant == "teal" else f"kpi-card {variant}"
    st.markdown(
        f"""
        <div class="{cls}">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-sub">{sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


@st.cache_data
def load_clean_data() -> pd.DataFrame:
    return pd.read_csv(CLEAN_CSV)


@st.cache_data
def load_flags_data() -> pd.DataFrame:
    return pd.read_csv(FLAGS_CSV)


@st.cache_data
def load_json_report(path_str: str) -> dict:
    p = Path(path_str)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def run_sql(query: str) -> pd.DataFrame:
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query(query, conn)


def apply_sidebar_filters(df_all: pd.DataFrame) -> pd.DataFrame:
    st.sidebar.markdown(f"<h3 style='color:{NAVY};margin-bottom:0.2rem;'>Global Filters</h3>", unsafe_allow_html=True)
    st.sidebar.caption("Filters update every KPI, chart, and table across this page.")

    exclude_dup = st.sidebar.toggle(
        "Exclude flagged duplicate anomaly",
        value=True,
        help="Excludes row 405 (Chandel, Mizoram), which duplicates row 393 (Chandel, Manipur) across all 107 indicators.",
    )
    df = df_all[df_all["is_duplicate_metric_anomaly"] == 0].copy() if exclude_dup else df_all.copy()

    regions = sorted(df["region"].dropna().unique().tolist())
    sel_regions = st.sidebar.multiselect("Region", regions, default=regions)
    if sel_regions:
        df = df[df["region"].isin(sel_regions)]

    states = sorted(df["state_ut"].dropna().unique().tolist())
    sel_states = st.sidebar.multiselect("State / UT", states, default=[])
    if sel_states:
        df = df[df["state_ut"].isin(sel_states)]

    lit_order = ["Low (<60%)", "Moderate (60-74.9%)", "High (75-84.9%)", "Very High (85%+)", "Unknown"]
    lit_opts = [x for x in lit_order if x in df["literacy_band"].unique()]
    sel_lit = st.sidebar.multiselect("Women's Literacy Band", lit_opts, default=lit_opts)
    if sel_lit:
        df = df[df["literacy_band"].isin(sel_lit)]

    tier_order = [
        "Critical Priority (60+)",
        "High Priority (45-59.9)",
        "Moderate Priority (30-44.9)",
        "Lower Need / Top Performing (<30)",
        "Insufficient Data",
    ]
    tier_opts = [x for x in tier_order if x in df["priority_tier"].unique()]
    sel_tiers = st.sidebar.multiselect("Priority Need Tier", tier_opts, default=tier_opts)
    if sel_tiers:
        df = df[df["priority_tier"].isin(sel_tiers)]

    st.sidebar.markdown("---")
    st.sidebar.markdown(f"**Active selection:** `{len(df)}` districts · `{df['state_ut'].nunique()}` States/UTs")
    st.sidebar.caption("All state/region averages are **unweighted district means** (NFHS-5, 2019–21).")
    return df
