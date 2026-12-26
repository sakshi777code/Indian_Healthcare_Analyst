"""NFHS-5 India: District-Level Healthcare Data Analytics Dashboard — Executive Overview."""
import plotly.express as px
import streamlit as st

from utils.data_loader import (
    CORAL,
    NAVY,
    REGION_COLORS,
    TEAL,
    apply_sidebar_filters,
    inject_custom_css,
    load_clean_data,
    render_kpi_card,
)

st.set_page_config(
    page_title="NFHS-5 India Healthcare Analytics",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)
inject_custom_css()

df_all = load_clean_data()
df = apply_sidebar_filters(df_all)

st.markdown(
    """
    <div class="hero-banner">
        <h1>NFHS-5 India: District-Level Healthcare Data Analytics Dashboard</h1>
        <p>Evidence-based public health analytics across 706 unique Indian districts (707 raw records), 36 States/UTs & 107 healthcare indicators · Clean White / Navy / Teal Portfolio Edition</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if df.empty:
    st.warning("No districts match the selected filters. Adjust sidebar selections to view data.")
    st.stop()

# KPI Row 1
c1, c2, c3, c4 = st.columns(4)
with c1:
    render_kpi_card(
        "Women's Literacy",
        f"{df['women_literacy'].mean():.1f}%",
        f"Median {df['women_literacy'].median():.1f}% · n={df['women_literacy'].notna().sum()}",
        variant="navy",
    )
with c2:
    render_kpi_card(
        "Institutional Births",
        f"{df['institutional_births'].mean():.1f}%",
        f"Median {df['institutional_births'].median():.1f}% · n={df['institutional_births'].notna().sum()}",
        variant="teal",
    )
with c3:
    render_kpi_card(
        "4+ Antenatal Visits",
        f"{df['four_or_more_antenatal_visits'].mean():.1f}%",
        f"Early ANC: {df['early_antenatal_checkup'].mean():.1f}%",
        variant="teal",
    )
with c4:
    render_kpi_card(
        "Children Fully Vaccinated",
        f"{df['children_fully_vaccinated'].mean():.1f}%",
        f"n={df['children_fully_vaccinated'].notna().sum()} districts with data",
        variant="navy",
    )

st.markdown("<div style='height:0.65rem'></div>", unsafe_allow_html=True)

# KPI Row 2
c5, c6, c7, c8 = st.columns(4)
with c5:
    render_kpi_card(
        "Child Anaemia (6–59 mo)",
        f"{df['child_anaemia'].mean():.1f}%",
        f"WHO Severe (≥40%): {(df['child_anaemia'] >= 40).sum()} districts",
        variant="alert",
    )
with c6:
    render_kpi_card(
        "Women's Anaemia (15–49)",
        f"{df['women_anaemia_all'].mean():.1f}%",
        f"Pregnant women: {df['pregnant_women_anaemia'].mean():.1f}%",
        variant="alert",
    )
with c7:
    render_kpi_card(
        "Child Stunting",
        f"{df['child_stunting'].mean():.1f}%",
        f"Underweight: {df['child_underweight'].mean():.1f}%",
        variant="alert",
    )
with c8:
    render_kpi_card(
        "Priority Need Index",
        f"{df['priority_need_index'].mean():.1f}",
        f"0 = Best · 100 = Most Urgent",
        variant="navy",
    )

st.markdown(
    """
    <div class="note-box">
        <b>Methodological Note:</b> National, regional, and state figures shown here are <b>unweighted district means</b>
        (not population-weighted state estimates). Correlations reflect district-level associations (ecological data) and do not imply causation.
    </div>
    """,
    unsafe_allow_html=True,
)

# Row of two executive charts
col_l, col_r = st.columns([1.25, 1])
with col_l:
    st.subheader("Regional Comparison: Core Maternal & Nutrition Indicators")
    reg_df = (
        df.groupby("region", as_index=False)
        .agg(
            districts=("district", "count"),
            women_literacy=("women_literacy", "mean"),
            institutional_births=("institutional_births", "mean"),
            four_or_more_antenatal_visits=("four_or_more_antenatal_visits", "mean"),
            child_anaemia=("child_anaemia", "mean"),
            child_stunting=("child_stunting", "mean"),
            priority_need_index=("priority_need_index", "mean"),
        )
        .sort_values("priority_need_index", ascending=False)
    )
    reg_melt = reg_df.melt(
        id_vars="region",
        value_vars=["women_literacy", "institutional_births", "four_or_more_antenatal_visits", "child_anaemia", "child_stunting"],
        var_name="Indicator",
        value_name="Average (%)",
    )
    reg_melt["Indicator"] = reg_melt["Indicator"].map({
        "women_literacy": "Women's Literacy",
        "institutional_births": "Institutional Births",
        "four_or_more_antenatal_visits": "4+ ANC Visits",
        "child_anaemia": "Child Anaemia",
        "child_stunting": "Child Stunting",
    })
    fig_reg = px.bar(
        reg_melt,
        x="region",
        y="Average (%)",
        color="Indicator",
        barmode="group",
        color_discrete_sequence=[NAVY, TEAL, "#36B5B0", CORAL, "#E09F3E"],
        template="plotly_white",
        height=390,
    )
    fig_reg.update_layout(
        margin=dict(l=10, r=10, t=20, b=10),
        xaxis_title="",
        yaxis_title="Unweighted District Mean (%)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5, title=""),
    )
    st.plotly_chart(fig_reg, use_container_width=True)

with col_r:
    st.subheader("Districts by Priority Need Tier")
    tier_order = [
        "Critical Priority (60+)",
        "High Priority (45-59.9)",
        "Moderate Priority (30-44.9)",
        "Lower Need / Top Performing (<30)",
        "Insufficient Data",
    ]
    tier_df = (
        df["priority_tier"].value_counts()
        .reindex([t for t in tier_order if t in df["priority_tier"].unique()])
        .reset_index()
    )
    tier_df.columns = ["Tier", "Districts"]
    fig_tier = px.bar(
        tier_df,
        y="Tier",
        x="Districts",
        orientation="h",
        text="Districts",
        color="Tier",
        color_discrete_map={
            "Critical Priority (60+)": CORAL,
            "High Priority (45-59.9)": "#E09F3E",
            "Moderate Priority (30-44.9)": "#3B82F6",
            "Lower Need / Top Performing (<30)": TEAL,
            "Insufficient Data": "#94A3B8",
        },
        template="plotly_white",
        height=390,
    )
    fig_tier.update_traces(textposition="outside")
    fig_tier.update_layout(
        margin=dict(l=10, r=25, t=20, b=10),
        showlegend=False,
        xaxis_title="Number of Districts",
        yaxis_title="",
        yaxis=dict(autorange="reversed"),
    )
    st.plotly_chart(fig_tier, use_container_width=True)

# Top 10 Highest-Need & Top 10 Lowest-Need Districts
col_a, col_b = st.columns(2)
with col_a:
    st.subheader("Top 10 Highest-Need Districts (Priority Action)")
    top_need = (
        df.dropna(subset=["priority_need_index"])
        .sort_values("priority_need_index", ascending=False)
        .head(10)[["district", "state_ut", "priority_need_index", "child_anaemia", "child_stunting", "institutional_births"]]
    )
    top_need.columns = ["District", "State/UT", "Need Index", "Child Anaemia %", "Stunting %", "Inst. Births %"]
    st.dataframe(top_need, use_container_width=True, hide_index=True)

with col_b:
    st.subheader("Top 10 Lowest-Need Districts (Benchmark Peers)")
    low_need = (
        df.dropna(subset=["priority_need_index"])
        .sort_values("priority_need_index", ascending=True)
        .head(10)[["district", "state_ut", "priority_need_index", "child_anaemia", "child_stunting", "institutional_births"]]
    )
    low_need.columns = ["District", "State/UT", "Need Index", "Child Anaemia %", "Stunting %", "Inst. Births %"]
    st.dataframe(low_need, use_container_width=True, hide_index=True)

st.markdown("---")
dl_col, info_col = st.columns([1, 2])
with dl_col:
    st.download_button(
        "Download Filtered Dataset (CSV)",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="nfhs5_filtered_districts.csv",
        mime="text/csv",
    )
with info_col:
    st.caption("Use the left navigation menu to explore **State Comparisons**, **District Explorer**, **Maternal & C-Section**, **Anaemia & Double Burden**, and **Data Quality & SQL**.")
