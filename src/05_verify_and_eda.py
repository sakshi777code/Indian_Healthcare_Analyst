"""
Step 05 — Independent Python Verification & Complete EDA (NFHS-5 India)
Cross-checks SQLite outputs against independent Pandas calculations, runs statistical
hypothesis tests with 95% confidence intervals, performs sensitivity checks
(n=706 vs n=707), and generates 8 clean Navy/Teal/White EDA charts.
"""
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats

BASE_DIR = Path(__file__).resolve().parent.parent
CLEAN_CSV = BASE_DIR / "data" / "processed" / "nfhs5_clean.csv"
FLAGS_CSV = BASE_DIR / "data" / "processed" / "nfhs5_reliability_flags.csv"
SQL_DIR = BASE_DIR / "outputs" / "sql_results"
FIG_DIR = BASE_DIR / "reports" / "figures"
OUT_JSON = BASE_DIR / "reports" / "validation" / "python_verification_report.json"

# Brand Palette: Clean White, Navy Blue, Teal + subtle accents
NAVY = "#0B2545"
NAVY_LIGHT = "#1D4E89"
TEAL = "#008B8B"
TEAL_LIGHT = "#36B5B0"
CORAL = "#D9534F"
AMBER = "#E09F3E"
SLATE = "#64748B"
BG = "#FFFFFF"
GRID = "#E2E8F0"

plt.rcParams.update({
    "figure.facecolor": BG,
    "axes.facecolor": BG,
    "axes.edgecolor": "#CBD5E1",
    "axes.labelcolor": NAVY,
    "xtick.color": "#334155",
    "ytick.color": "#334155",
    "text.color": NAVY,
    "axes.titleweight": "bold",
    "axes.titlesize": 13,
    "axes.labelsize": 10.5,
    "font.family": "DejaVu Sans",
    "grid.color": GRID,
    "grid.linestyle": "--",
    "grid.linewidth": 0.6,
})


def fisher_ci(r: float, n: int, alpha: float = 0.05):
    if n <= 3 or abs(r) >= 1.0:
        return (None, None)
    z = 0.5 * math.log((1 + r) / (1 - r))
    se = 1 / math.sqrt(n - 3)
    z_crit = stats.norm.ppf(1 - alpha / 2)
    lo = math.tanh(z - z_crit * se)
    hi = math.tanh(z + z_crit * se)
    return (round(lo, 4), round(hi, 4))


def corr_summary(df: pd.DataFrame, x: str, y: str):
    sub = df[[x, y]].dropna()
    n = len(sub)
    r_p, p_p = stats.pearsonr(sub[x], sub[y])
    r_s, p_s = stats.spearmanr(sub[x], sub[y])
    slope, intercept, _, _, std_err = stats.linregress(sub[x], sub[y])
    ci_lo, ci_hi = fisher_ci(r_p, n)
    return {
        "x": x,
        "y": y,
        "n": int(n),
        "pearson_r": round(float(r_p), 4),
        "pearson_p": float(f"{p_p:.3e}"),
        "pearson_ci95_low": ci_lo,
        "pearson_ci95_high": ci_hi,
        "r_squared": round(float(r_p ** 2), 4),
        "spearman_rho": round(float(r_s), 4),
        "spearman_p": float(f"{p_s:.3e}"),
        "ols_slope": round(float(slope), 4),
        "ols_intercept": round(float(intercept), 4),
    }


def main():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)

    df_all = pd.read_csv(CLEAN_CSV)
    df = df_all[df_all["is_duplicate_metric_anomaly"] == 0].copy()
    flags = pd.read_csv(FLAGS_CSV)

    # 1. Cross-verify Pandas vs SQLite outputs
    sql_audit = pd.read_csv(SQL_DIR / "Q01_dataset_audit_summary.csv").iloc[0]
    sql_state = pd.read_csv(SQL_DIR / "Q02_state_kpi_summary.csv")
    sql_region = pd.read_csv(SQL_DIR / "Q03_region_kpi_summary.csv")
    sql_lit = pd.read_csv(SQL_DIR / "Q04_literacy_band_outcomes.csv")
    sql_tiers = pd.read_csv(SQL_DIR / "Q10_priority_tier_distribution.csv")

    checks = []

    def check_eq(name, py_val, sql_val, tol=0.02):
        diff = abs(float(py_val) - float(sql_val))
        passed = diff <= tol
        checks.append({
            "check": name,
            "python_value": round(float(py_val), 4),
            "sql_value": round(float(sql_val), 4),
            "abs_diff": round(diff, 6),
            "tolerance": tol,
            "passed": bool(passed),
        })

    check_eq("total_raw_rows", len(df_all), sql_audit["total_raw_rows"], tol=0)
    check_eq("unique_metric_districts", len(df), sql_audit["unique_metric_districts"], tol=0)
    check_eq("total_states_uts", df["state_ut"].nunique(), sql_audit["total_states_uts"], tol=0)
    check_eq("total_households_surveyed", df_all["households_surveyed"].sum(), sql_audit["total_households_surveyed"], tol=0)
    check_eq("total_women_interviewed", df_all["women_interviewed"].sum(), sql_audit["total_women_interviewed"], tol=0)
    check_eq("total_men_interviewed", df_all["men_interviewed"].sum(), sql_audit["total_men_interviewed"], tol=0)
    check_eq("total_suppressed_cells", df_all["suppressed_indicator_count"].sum(), sql_audit["total_suppressed_cells"], tol=0)
    check_eq("total_low_sample_cells", df_all["low_sample_indicator_count"].sum(), sql_audit["total_low_sample_cells"], tol=0)

    # Check every state mean across 5 key KPIs
    py_state = df.groupby(["state_ut", "region"], as_index=False).agg(
        avg_women_literacy=("women_literacy", "mean"),
        avg_institutional_births=("institutional_births", "mean"),
        avg_child_anaemia=("child_anaemia", "mean"),
        avg_women_anaemia=("women_anaemia_all", "mean"),
        avg_priority_need_index=("priority_need_index", "mean"),
    )
    merged_state = py_state.merge(sql_state, on=["state_ut", "region"], suffixes=("_py", "_sql"))
    max_state_diffs = {}
    for col in ["avg_women_literacy", "avg_institutional_births", "avg_child_anaemia", "avg_women_anaemia", "avg_priority_need_index"]:
        d = (merged_state[f"{col}_py"] - merged_state[f"{col}_sql"]).abs().max()
        max_state_diffs[col] = round(float(d), 6)
        check_eq(f"state_max_diff_{col}", d, 0.0, tol=0.01)

    # Check region counts & means
    py_region = df.groupby("region", as_index=False).agg(district_count=("district", "count"))
    merged_reg = py_region.merge(sql_region, on="region", suffixes=("_py", "_sql"))
    check_eq("region_max_district_count_diff", (merged_reg["district_count_py"] - merged_reg["district_count_sql"]).abs().max(), 0.0, tol=0)

    # 2. National Unweighted District Distributions (n = 706)
    core_cols = [
        "women_literacy", "women_10_years_schooling", "women_married_before_18", "teenage_pregnancy",
        "menstrual_hygiene", "early_antenatal_checkup", "four_or_more_antenatal_visits",
        "ifa_100_days", "institutional_births", "maternal_postnatal_care",
        "caesarean_births", "public_facility_caesarean", "private_facility_caesarean",
        "children_fully_vaccinated", "child_anaemia", "women_anaemia_all", "pregnant_women_anaemia",
        "child_stunting", "child_wasting", "child_underweight",
        "women_underweight_bmi", "women_overweight_obese_bmi",
        "women_high_blood_pressure", "men_high_blood_pressure",
        "women_high_very_high_blood_sugar", "men_high_very_high_blood_sugar",
        "improved_sanitation", "clean_cooking_fuel", "health_insurance_coverage",
        "priority_need_index",
    ]
    dist_stats = {}
    for c in core_cols:
        s = df[c].dropna()
        q1, q3 = s.quantile(0.25), s.quantile(0.75)
        dist_stats[c] = {
            "n": int(len(s)),
            "mean": round(float(s.mean()), 2),
            "median": round(float(s.median()), 2),
            "std": round(float(s.std()), 2),
            "iqr": round(float(q3 - q1), 2),
            "q1": round(float(q1), 2),
            "q3": round(float(q3), 2),
            "min": round(float(s.min()), 2),
            "max": round(float(s.max()), 2),
            "skewness": round(float(s.skew()), 3),
        }

    # 3. Correlation & Regression Evidence
    pairs = [
        ("women_literacy", "institutional_births"),
        ("women_literacy", "four_or_more_antenatal_visits"),
        ("women_literacy", "women_married_before_18"),
        ("women_literacy", "child_stunting"),
        ("women_literacy", "children_fully_vaccinated"),
        ("women_anaemia_all", "child_anaemia"),
        ("pregnant_women_anaemia", "child_anaemia"),
        ("improved_sanitation", "child_stunting"),
        ("clean_cooking_fuel", "child_stunting"),
        ("women_overweight_obese_bmi", "women_high_blood_pressure"),
        ("women_overweight_obese_bmi", "women_high_very_high_blood_sugar"),
        ("women_10_years_schooling", "women_overweight_obese_bmi"),
    ]
    correlations = [corr_summary(df, x, y) for x, y in pairs]

    # Sensitivity Check: n=706 vs n=707
    sens_707_lit_inst = corr_summary(df_all, "women_literacy", "institutional_births")
    sens_707_anaemia = corr_summary(df_all, "women_anaemia_all", "child_anaemia")

    # Sensitivity Check: exclude low-sample flagged estimates for women_anaemia_all & child_anaemia
    low_sample_anaemia = set(
        flags[flags["indicator"].isin(["women_anaemia_all", "child_anaemia"]) & (flags["reliability_flag"] == "low_sample_25_49")]["source_row_id"]
    )
    df_no_low_anaemia = df[~df["source_row_id"].isin(low_sample_anaemia)]
    sens_std_anaemia = corr_summary(df_no_low_anaemia, "women_anaemia_all", "child_anaemia")

    # C-section headline stats
    cs_valid = df["caesarean_births"].dropna()
    cs_pub = df["public_facility_caesarean"].dropna()
    cs_priv = df["private_facility_caesarean"].dropna()
    cs_both = df[["public_facility_caesarean", "private_facility_caesarean"]].dropna()
    csection_stats = {
        "districts_overall_gt_15pct": int((cs_valid > 15).sum()),
        "districts_overall_gt_15pct_share": round(100.0 * (cs_valid > 15).mean(), 2),
        "districts_overall_gt_30pct": int((cs_valid > 30).sum()),
        "districts_overall_gt_30pct_share": round(100.0 * (cs_valid > 30).mean(), 2),
        "mean_public_csection": round(float(cs_pub.mean()), 2),
        "mean_private_csection": round(float(cs_priv.mean()), 2),
        "paired_n": int(len(cs_both)),
        "paired_mean_gap_pp": round(float((cs_both["private_facility_caesarean"] - cs_both["public_facility_caesarean"]).mean()), 2),
        "private_gt_50pct_districts": int((cs_priv > 50).sum()),
        "private_gt_50pct_share": round(100.0 * (cs_priv > 50).mean(), 2),
    }

    # Maternal Care Funnel (unweighted district means)
    funnel_stages = [
        ("Early ANC Checkup (1st Trimester)", "early_antenatal_checkup"),
        ("4+ Antenatal Visits", "four_or_more_antenatal_visits"),
        ("IFA Consumed 100+ Days", "ifa_100_days"),
        ("Institutional Births", "institutional_births"),
        ("Maternal Postnatal Care (2 days)", "maternal_postnatal_care"),
    ]
    funnel_summary = [
        {"stage": label, "indicator": col, "mean_pct": round(float(df[col].mean()), 2), "median_pct": round(float(df[col].median()), 2)}
        for label, col in funnel_stages
    ]

    # Anaemia severity counts (WHO >=40% = Severe public health problem!)
    anaemia_stats = {
        "child_anaemia_ge_40pct_districts": int((df["child_anaemia"] >= 40).sum()),
        "child_anaemia_ge_40pct_share": round(100.0 * (df["child_anaemia"] >= 40).mean(), 2),
        "child_anaemia_ge_60pct_districts": int((df["child_anaemia"] >= 60).sum()),
        "child_anaemia_ge_60pct_share": round(100.0 * (df["child_anaemia"] >= 60).mean(), 2),
        "women_anaemia_ge_40pct_districts": int((df["women_anaemia_all"] >= 40).sum()),
        "women_anaemia_ge_40pct_share": round(100.0 * (df["women_anaemia_all"] >= 40).mean(), 2),
        "women_anaemia_ge_60pct_districts": int((df["women_anaemia_all"] >= 60).sum()),
        "women_anaemia_ge_60pct_share": round(100.0 * (df["women_anaemia_all"] >= 60).mean(), 2),
    }

    # --- GENERATE 8 PUBLICATION-GRADE CHARTS ---

    # Chart 1: Women's Literacy Distribution
    fig, ax = plt.subplots(figsize=(9, 5))
    lit = df["women_literacy"].dropna()
    ax.hist(lit, bins=26, color=TEAL, edgecolor=BG, alpha=0.88, density=True, label="District histogram")
    sns.kdeplot(lit, ax=ax, color=NAVY, linewidth=2.2, label="Density curve (KDE)")
    ax.axvline(lit.mean(), color=CORAL, linestyle="--", linewidth=1.8, label=f"Mean: {lit.mean():.1f}%")
    ax.axvline(lit.median(), color=AMBER, linestyle="-.", linewidth=1.8, label=f"Median: {lit.median():.1f}%")
    ax.set_title("Distribution of Women's Literacy Across Indian Districts (NFHS-5, n=706)")
    ax.set_xlabel("Women's Literacy Rate (%)")
    ax.set_ylabel("Density")
    ax.grid(axis="y", alpha=0.5)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "01_women_literacy_distribution.png", dpi=160)
    plt.close()

    # Chart 2: Women's Literacy vs Institutional Births
    c_li = next(c for c in correlations if c["x"] == "women_literacy" and c["y"] == "institutional_births")
    fig, ax = plt.subplots(figsize=(9.5, 5.5))
    region_palette = {
        "South": TEAL, "North": NAVY, "West": "#3B82F6",
        "Central": AMBER, "East": CORAL, "Northeast": "#7C3AED", "Islands": SLATE,
    }
    for reg, grp in df.groupby("region"):
        ax.scatter(grp["women_literacy"], grp["institutional_births"], s=36, alpha=0.72,
                   color=region_palette.get(reg, SLATE), edgecolor="white", linewidth=0.3, label=reg)
    x_line = np.linspace(df["women_literacy"].min(), df["women_literacy"].max(), 100)
    ax.plot(x_line, c_li["ols_slope"] * x_line + c_li["ols_intercept"], color=NAVY, linewidth=2.2,
            linestyle="--", label=f"OLS trend (r={c_li['pearson_r']:.2f}, R²={c_li['r_squared']:.2f})")
    ax.set_title("Women's Literacy vs. Institutional Births by Region (District-Level, n=706)")
    ax.set_xlabel("Women's Literacy (%)")
    ax.set_ylabel("Institutional Births (%)")
    ax.grid(alpha=0.45)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(title="Region", bbox_to_anchor=(1.02, 1), loc="upper left", frameon=False, fontsize=9)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "02_literacy_vs_institutional_births.png", dpi=160)
    plt.close()

    # Chart 3: Women's Anaemia vs Child Anaemia
    c_an = next(c for c in correlations if c["x"] == "women_anaemia_all" and c["y"] == "child_anaemia")
    fig, ax = plt.subplots(figsize=(9.5, 5.5))
    for reg, grp in df.groupby("region"):
        ax.scatter(grp["women_anaemia_all"], grp["child_anaemia"], s=36, alpha=0.72,
                   color=region_palette.get(reg, SLATE), edgecolor="white", linewidth=0.3, label=reg)
    x_line = np.linspace(df["women_anaemia_all"].min(), df["women_anaemia_all"].max(), 100)
    ax.plot(x_line, c_an["ols_slope"] * x_line + c_an["ols_intercept"], color=NAVY, linewidth=2.2,
            linestyle="--", label=f"OLS trend (r={c_an['pearson_r']:.2f}, R²={c_an['r_squared']:.2f})")
    ax.axhline(40, color=CORAL, linestyle=":", linewidth=1.3, label="WHO Severe Anaemia Threshold (40%)")
    ax.axvline(40, color=CORAL, linestyle=":", linewidth=1.3)
    ax.set_title("Intergenerational Burden: Women's Anaemia vs. Child Anaemia (n=706)")
    ax.set_xlabel("Women's Anaemia — All Women 15–49 (%)")
    ax.set_ylabel("Child Anaemia — 6–59 Months (%)")
    ax.grid(alpha=0.45)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(title="Region", bbox_to_anchor=(1.02, 1), loc="upper left", frameon=False, fontsize=9)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "03_women_vs_child_anaemia.png", dpi=160)
    plt.close()

    # Chart 4: Maternal Care Funnel
    fig, ax = plt.subplots(figsize=(9.5, 5))
    stages = [f["stage"] for f in funnel_summary]
    vals = [f["mean_pct"] for f in funnel_summary]
    colors_funnel = [NAVY, NAVY_LIGHT, CORAL, TEAL, TEAL_LIGHT]
    bars = ax.barh(stages[::-1], vals[::-1], color=colors_funnel[::-1], height=0.6)
    for bar, v in zip(bars, vals[::-1]):
        ax.text(v + 1.0, bar.get_y() + bar.get_height() / 2, f"{v:.1f}%", va="center", fontweight="bold", color=NAVY, fontsize=10)
    ax.set_xlim(0, 106)
    ax.set_title("Maternal Care Continuum Funnel (Unweighted District Means, n=706)")
    ax.set_xlabel("Average District Coverage (%)")
    ax.grid(axis="x", alpha=0.45)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "04_maternal_care_funnel_regions.png", dpi=160)
    plt.close()

    # Chart 5: Public vs Private C-Section Rates (Top 15 States by Overall C-Section)
    cs_st = pd.read_csv(SQL_DIR / "Q06_csection_public_vs_private.csv").dropna(subset=["avg_private_csection", "avg_public_csection"]).head(15)
    fig, ax = plt.subplots(figsize=(10, 6.2))
    y_pos = np.arange(len(cs_st))
    ax.hlines(y=y_pos, xmin=cs_st["avg_public_csection"], xmax=cs_st["avg_private_csection"], color="#94A3B8", linewidth=2.4)
    ax.scatter(cs_st["avg_public_csection"], y_pos, color=TEAL, s=85, label="Public Facility C-Section %", zorder=3)
    ax.scatter(cs_st["avg_private_csection"], y_pos, color=NAVY, s=85, label="Private Facility C-Section %", zorder=3)
    ax.axvline(15, color=CORAL, linestyle="--", linewidth=1.4, label="WHO Upper Reference (15%)")
    ax.set_yticks(y_pos)
    ax.set_yticklabels(cs_st["state_ut"])
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_title("Public vs. Private Facility C-Section Rates — Top 15 States/UTs")
    ax.set_xlabel("Average District Caesarean Delivery Rate (%)")
    ax.grid(axis="x", alpha=0.45)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, loc="lower right")
    plt.tight_layout()
    plt.savefig(FIG_DIR / "05_csection_public_vs_private_states.png", dpi=160)
    plt.close()

    # Chart 6: Double Burden Matrix (Child Stunting vs Women Overweight/Obese)
    db_st = pd.read_csv(SQL_DIR / "Q09_double_burden_states.csv")
    fig, ax = plt.subplots(figsize=(10, 6))
    for reg, grp in db_st.groupby("region"):
        ax.scatter(grp["avg_child_stunting"], grp["avg_women_overweight"],
                   s=grp["district_count"] * 9 + 40, alpha=0.82,
                   color=region_palette.get(reg, SLATE), edgecolor="white", linewidth=0.8, label=reg)
    ax.axvline(30, color=AMBER, linestyle="--", linewidth=1.2)
    ax.axhline(20, color=AMBER, linestyle="--", linewidth=1.2)
    # Annotate key states
    highlight = {"Bihar", "Meghalaya", "Jharkhand", "Kerala", "Punjab", "Tamil Nadu", "Telangana", "Goa", "Uttar Pradesh", "Gujarat", "Madhya Pradesh", "Assam"}
    for _, row in db_st.iterrows():
        if row["state_ut"] in highlight:
            ax.annotate(row["state_ut"], (row["avg_child_stunting"], row["avg_women_overweight"]),
                        xytext=(5, 4), textcoords="offset points", fontsize=8.2, color=NAVY)
    ax.set_title("India's Double Burden of Malnutrition: Child Stunting vs. Women's Overweight/Obesity")
    ax.set_xlabel("Average District Child Stunting (%)")
    ax.set_ylabel("Average District Women Overweight/Obese BMI (%)")
    ax.grid(alpha=0.4)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(title="Region (bubble = districts)", bbox_to_anchor=(1.02, 1), loc="upper left", frameon=False, fontsize=8.5)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "06_double_burden_matrix.png", dpi=160)
    plt.close()

    # Chart 7: Composite Priority Need Index — Highest 10 & Lowest 10 States
    st_rank = sql_state.sort_values("avg_priority_need_index", ascending=False)
    top_bottom = pd.concat([st_rank.head(10), st_rank.tail(10)])
    fig, ax = plt.subplots(figsize=(10, 6.5))
    colors_tb = [CORAL] * 10 + [TEAL] * 10
    bars = ax.barh(top_bottom["state_ut"], top_bottom["avg_priority_need_index"], color=colors_tb, height=0.68)
    for bar, v in zip(bars, top_bottom["avg_priority_need_index"]):
        ax.text(v + 0.8, bar.get_y() + bar.get_height() / 2, f"{v:.1f}", va="center", fontsize=8.8, color=NAVY)
    ax.invert_yaxis()
    ax.set_xlim(0, max(top_bottom["avg_priority_need_index"]) + 10)
    ax.set_title("District Healthcare Priority Need Index — Highest 10 vs. Lowest 10 States/UTs")
    ax.set_xlabel("Average Priority Need Index (0 = Best / Lowest Need, 100 = Most Urgent)")
    ax.grid(axis="x", alpha=0.45)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "07_priority_index_top_bottom_states.png", dpi=160)
    plt.close()

    # Chart 8: Correlation Heatmap of 10 Core Indicators
    hm_cols = [
        "women_literacy", "women_married_before_18", "institutional_births",
        "four_or_more_antenatal_visits", "children_fully_vaccinated",
        "child_anaemia", "women_anaemia_all", "child_stunting",
        "improved_sanitation", "women_overweight_obese_bmi",
    ]
    hm_labels = [
        "Women Literacy", "Married <18", "Inst. Births", "4+ ANC Visits",
        "Fully Vaccinated", "Child Anaemia", "Women Anaemia", "Child Stunting",
        "Sanitation", "Overweight (W)",
    ]
    corr_mat = df[hm_cols].corr()
    fig, ax = plt.subplots(figsize=(10, 7.5))
    cmap = sns.diverging_palette(10, 185, s=80, l=42, as_cmap=True)
    sns.heatmap(corr_mat, annot=True, fmt=".2f", cmap=cmap, center=0, vmin=-1, vmax=1,
                xticklabels=hm_labels, yticklabels=hm_labels, linewidths=0.5, ax=ax, cbar_kws={"label": "Pearson r"})
    ax.set_title("Correlation Matrix — 10 Core District Healthcare Indicators (NFHS-5, n=706)")
    plt.xticks(rotation=35, ha="right")
    plt.tight_layout()
    plt.savefig(FIG_DIR / "08_core_correlation_heatmap.png", dpi=160)
    plt.close()

    # Save full verification report JSON
    all_passed = all(c["passed"] for c in checks)
    report = {
        "all_sql_python_checks_passed": all_passed,
        "checks": checks,
        "max_state_mean_diffs": max_state_diffs,
        "distributions_n706": dist_stats,
        "correlations_n706": correlations,
        "sensitivity_checks": {
            "women_literacy_vs_inst_births_n707_all": sens_707_lit_inst,
            "women_anaemia_vs_child_anaemia_n707_all": sens_707_anaemia,
            "women_anaemia_vs_child_anaemia_excluding_low_sample_flags": sens_std_anaemia,
        },
        "csection_stats": csection_stats,
        "maternal_care_funnel": funnel_summary,
        "anaemia_severity": anaemia_stats,
        "figures_generated": sorted([p.name for p in FIG_DIR.glob("*.png")]),
    }
    OUT_JSON.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(f"SQL vs Python checks passed: {all_passed} ({sum(c['passed'] for c in checks)}/{len(checks)})")
    print(f"Max state mean diffs: {max_state_diffs}")
    print("\nKey Correlations (n=706):")
    for c in correlations:
        print(f"  {c['x']} vs {c['y']}: r={c['pearson_r']:+.3f} (95% CI [{c['pearson_ci95_low']:+.3f}, {c['pearson_ci95_high']:+.3f}], p={c['pearson_p']:.2e}) | rho={c['spearman_rho']:+.3f}")
    print(f"\nMaternal Care Funnel:")
    for f in funnel_summary:
        print(f"  {f['stage']}: mean={f['mean_pct']:.1f}% | median={f['median_pct']:.1f}%")
    print(f"\nC-Section Stats: {csection_stats}")
    print(f"Anaemia Severity: {anaemia_stats}")
    print(f"Figures saved ({len(report['figures_generated'])}): {FIG_DIR}")


if __name__ == "__main__":
    main()
