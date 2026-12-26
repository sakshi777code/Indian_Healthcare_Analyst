"""Page 5 — Data Quality, Reliability Audit & Live SQL Explorer."""
import plotly.express as px
import streamlit as st

from utils.data_loader import (
    CORAL,
    NAVY,
    PY_VER_JSON,
    TEAL,
    VAL_JSON,
    inject_custom_css,
    load_flags_data,
    load_json_report,
    render_kpi_card,
    run_sql,
)

st.set_page_config(page_title="Data Quality & SQL | NFHS-5", page_icon="🛡️", layout="wide")
inject_custom_css()

st.markdown(
    """
    <div class="hero-banner">
        <h1>Data Quality, Reliability Audit & SQL Workbench</h1>
        <p>Full analytical transparency: NFHS-5 sample-size suppression flags, duplicate anomaly audit, Python-vs-SQL verification, and live SQLite queries.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

val = load_json_report(str(VAL_JSON))
ver = load_json_report(str(PY_VER_JSON))
flags = load_flags_data()

cell = val.get("cell_audit", {})
k1, k2, k3, k4 = st.columns(4)
with k1:
    render_kpi_card("Raw District Rows", f"{val.get('row_count', 707)}", "706 unique + 1 flagged duplicate", variant="navy")
with k2:
    render_kpi_card("Suppressed Cells (*)", f"{cell.get('suppressed_star_cells', 4132):,}", f"{cell.get('suppressed_pct', 5.46)}% (<25 unweighted cases)", variant="alert")
with k3:
    render_kpi_card("Low-Sample Cells (...)", f"{cell.get('low_sample_paren_cells', 5067):,}", f"{cell.get('low_sample_pct', 6.7)}% (25–49 unweighted cases)", variant="teal")
with k4:
    status = "PASS" if ver.get("all_sql_python_checks_passed") else "CHECK"
    render_kpi_card("SQL ↔ Python Verification", status, f"{sum(c['passed'] for c in ver.get('checks', []))}/{len(ver.get('checks', []))} checks passed", variant="teal" if status == "PASS" else "alert")

st.markdown(
    """
    <div class="warn-box">
        <b>Key Data Integrity Catch — Identical Metric Vector:</b> Row <code>393</code> (<code>Chandel, Manipur</code>) and Row <code>405</code> (<code>Chandel, Mizoram</code>)
        contain <b>100% identical values across all 107 indicators</b>. Rather than silently deleting data, the cleaned master dataset keeps both rows
        and flags Row 405 with <code>is_duplicate_metric_anomaly = 1</code>. Analytical views default to <b>n = 706</b> unique records and allow toggling Row 405 back in.
    </div>
    """,
    unsafe_allow_html=True,
)

col1, col2 = st.columns(2)
with col1:
    st.subheader("Top 15 Indicators with Suppressed Values (*)")
    top_sup = (
        flags[flags["reliability_flag"] == "suppressed_lt25"]
        .groupby("indicator", as_index=False)
        .size()
        .sort_values("size", ascending=False)
        .head(15)
    )
    fig_s = px.bar(top_sup, y="indicator", x="size", orientation="h", color_discrete_sequence=[CORAL], template="plotly_white", height=420, labels={"size": "Suppressed Districts (*)", "indicator": ""})
    fig_s.update_layout(yaxis=dict(autorange="reversed"), margin=dict(l=10, r=10, t=15, b=10))
    st.plotly_chart(fig_s, use_container_width=True)

with col2:
    st.subheader("Python vs. SQLite Verification Audit")
    if ver.get("checks"):
        st.dataframe(ver["checks"], use_container_width=True, hide_index=True)

st.markdown("---")
st.subheader("Interactive SQL Workbench (SQLite: `data/nfhs5_analytics.db`)")
preset_queries = {
    "State KPI Summary": "SELECT state_ut, region, COUNT(*) AS districts, ROUND(AVG(women_literacy),1) AS lit, ROUND(AVG(institutional_births),1) AS inst_births, ROUND(AVG(child_anaemia),1) AS child_anaemia, ROUND(AVG(priority_need_index),1) AS need_idx FROM districts WHERE is_duplicate_metric_anomaly = 0 GROUP BY state_ut, region ORDER BY need_idx DESC;",
    "Top 15 Districts — Highest Child Anaemia": "SELECT district, state_ut, child_anaemia, women_anaemia_all, pregnant_women_anaemia, ifa_100_days FROM districts WHERE is_duplicate_metric_anomaly = 0 ORDER BY child_anaemia DESC LIMIT 15;",
    "Flagged Duplicate Metric Anomaly": "SELECT source_row_id, district, state_ut, region, is_duplicate_metric_anomaly, women_literacy, institutional_births, child_anaemia FROM districts WHERE district = 'Chandel';",
    "Top 15 Private C-Section Districts": "SELECT district, state_ut, caesarean_births, public_facility_caesarean, private_facility_caesarean, csection_private_public_gap_pp FROM districts WHERE is_duplicate_metric_anomaly = 0 AND private_facility_caesarean IS NOT NULL ORDER BY private_facility_caesarean DESC LIMIT 15;",
}
choice = st.selectbox("Choose a sample SQL query", list(preset_queries.keys()))
sql_text = st.text_area("SQL Query (read-only SELECT)", value=preset_queries[choice], height=120)
if st.button("Run SQL Query", type="primary"):
    if not sql_text.strip().lower().startswith("select"):
        st.error("Only read-only SELECT queries are permitted in the dashboard workbench.")
    else:
        try:
            res = run_sql(sql_text)
            st.success(f"Returned {len(res)} rows × {len(res.columns)} columns")
            st.dataframe(res, use_container_width=True, hide_index=True)
        except Exception as e:
            st.error(f"SQL Error: {e}")
