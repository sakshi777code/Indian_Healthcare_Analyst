"""Page 2 — District Explorer & Dynamic Correlation Lab."""
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

from utils.data_loader import (
    CORAL,
    INDICATOR_LABELS,
    NAVY,
    REGION_COLORS,
    TEAL,
    apply_sidebar_filters,
    inject_custom_css,
    load_clean_data,
    pretty_label,
    render_kpi_card,
)

st.set_page_config(page_title="District Explorer | NFHS-5", page_icon="🔎", layout="wide")
inject_custom_css()

df_all = load_clean_data()
df = apply_sidebar_filters(df_all)

st.markdown(
    """
    <div class="hero-banner">
        <h1>District Drilldown & Correlation Explorer</h1>
        <p>Inspect any two of 107 healthcare indicators with live Pearson/Spearman statistics, and open a full single-district scorecard.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if df.empty:
    st.warning("No districts match the current filters.")
    st.stop()

st.subheader("Dynamic Two-Indicator Correlation Lab")
numeric_cols = [
    c for c in df.select_dtypes(include=[np.number]).columns
    if c not in ("source_row_id", "is_duplicate_metric_anomaly")
]
default_x = numeric_cols.index("women_literacy") if "women_literacy" in numeric_cols else 0
default_y = numeric_cols.index("institutional_births") if "institutional_births" in numeric_cols else 1

cx, cy = st.columns(2)
with cx:
    x_col = st.selectbox("X-Axis Indicator", numeric_cols, index=default_x, format_func=pretty_label)
with cy:
    y_col = st.selectbox("Y-Axis Indicator", numeric_cols, index=default_y, format_func=pretty_label)

sub = df[[x_col, y_col, "district", "state_ut", "region", "priority_need_index"]].dropna(subset=[x_col, y_col])
if len(sub) >= 4:
    r_p, p_p = stats.pearsonr(sub[x_col], sub[y_col])
    r_s, _ = stats.spearmanr(sub[x_col], sub[y_col])
    slope, intercept, _, _, _ = stats.linregress(sub[x_col], sub[y_col])

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Pearson r", f"{r_p:+.3f}", f"R² = {r_p**2:.3f}", variant="navy")
    with k2:
        render_kpi_card("Spearman ρ", f"{r_s:+.3f}", "Rank-order correlation", variant="teal")
    with k3:
        render_kpi_card("p-value", f"{p_p:.2e}", "Statistically sig." if p_p < 0.05 else "Not sig. (α=0.05)", variant="teal" if p_p < 0.05 else "alert")
    with k4:
        render_kpi_card("Valid Districts (n)", f"{len(sub)}", f"OLS slope: {slope:+.2f}", variant="navy")

    fig = px.scatter(
        sub,
        x=x_col,
        y=y_col,
        color="region",
        color_discrete_map=REGION_COLORS,
        hover_name="district",
        hover_data={"state_ut": True, "priority_need_index": ":.1f", x_col: ":.1f", y_col: ":.1f"},
        labels={x_col: pretty_label(x_col), y_col: pretty_label(y_col), "region": "Region"},
        template="plotly_white",
        height=460,
    )
    xs = np.linspace(sub[x_col].min(), sub[x_col].max(), 100)
    fig.add_trace(
        go.Scatter(
            x=xs,
            y=slope * xs + intercept,
            mode="lines",
            name=f"OLS Trend (r={r_p:.2f})",
            line=dict(color=NAVY, width=2.3, dash="dash"),
        )
    )
    fig.update_layout(margin=dict(l=10, r=10, t=20, b=10))
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Not enough non-missing districts in the current filter selection to compute correlation.")

st.markdown("---")
st.subheader("Single-District Scorecard vs. State & National Means")

df_choice = df.copy()
df_choice["label"] = df_choice["district"] + " (" + df_choice["state_ut"] + ")"
sel_label = st.selectbox("Select a District", sorted(df_choice["label"].tolist()))
sel_row = df_choice[df_choice["label"] == sel_label].iloc[0]
st_subset = df_all[(df_all["state_ut"] == sel_row["state_ut"]) & (df_all["is_duplicate_metric_anomaly"] == 0)]
nat_subset = df_all[df_all["is_duplicate_metric_anomaly"] == 0]

score_cols = [
    "women_literacy", "institutional_births", "four_or_more_antenatal_visits",
    "ifa_100_days", "children_fully_vaccinated", "child_anaemia",
    "women_anaemia_all", "child_stunting", "improved_sanitation", "caesarean_births",
]
comp_rows = []
for c in score_cols:
    comp_rows.append({
        "Indicator": pretty_label(c),
        "District": sel_row[c],
        f"{sel_row['state_ut']} Mean": round(st_subset[c].mean(), 1),
        "India Mean (n=706)": round(nat_subset[c].mean(), 1),
    })

sc1, sc2 = st.columns([1, 1.4])
with sc1:
    st.markdown(f"**District:** {sel_row['district']}  \n**State/UT:** {sel_row['state_ut']} ({sel_row['region']})  \n**Priority Tier:** {sel_row['priority_tier']}  \n**Priority Need Index:** `{sel_row['priority_need_index']}` / 100  \n**Data Completeness:** `{sel_row['data_completeness_pct']}%` (`{int(sel_row['suppressed_indicator_count'])}` suppressed, `{int(sel_row['low_sample_indicator_count'])}` low-sample)")
    st.dataframe(comp_rows, use_container_width=True, hide_index=True)
with sc2:
    fig_sc = go.Figure()
    labels_sc = [r["Indicator"] for r in comp_rows]
    fig_sc.add_trace(go.Bar(name=sel_row["district"], y=labels_sc, x=[r["District"] for r in comp_rows], orientation="h", marker_color=TEAL))
    fig_sc.add_trace(go.Scatter(name=f"{sel_row['state_ut']} Mean", y=labels_sc, x=[r[f"{sel_row['state_ut']} Mean"] for r in comp_rows], mode="markers", marker=dict(color=NAVY, size=9, symbol="diamond")))
    fig_sc.add_trace(go.Scatter(name="India Mean", y=labels_sc, x=[r["India Mean (n=706)"] for r in comp_rows], mode="markers", marker=dict(color=CORAL, size=8, symbol="x")))
    fig_sc.update_layout(
        template="plotly_white",
        height=430,
        margin=dict(l=10, r=10, t=20, b=10),
        xaxis_title="Percentage (%)",
        yaxis=dict(autorange="reversed"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
    )
    st.plotly_chart(fig_sc, use_container_width=True)
