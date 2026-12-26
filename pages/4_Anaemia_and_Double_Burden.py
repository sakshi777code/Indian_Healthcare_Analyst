"""Page 4 — Anaemia, Malnutrition & NCD Double Burden."""
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.data_loader import (
    AMBER,
    CORAL,
    NAVY,
    REGION_COLORS,
    TEAL,
    apply_sidebar_filters,
    inject_custom_css,
    load_clean_data,
    render_kpi_card,
)

st.set_page_config(page_title="Anaemia & Double Burden | NFHS-5", page_icon="🩺", layout="wide")
inject_custom_css()

df_all = load_clean_data()
df = apply_sidebar_filters(df_all)

st.markdown(
    """
    <div class="hero-banner">
        <h1>Anaemia, Malnutrition & NCD Double Burden</h1>
        <p>Track India's overlapping public health challenge: persistent child/maternal anaemia & undernutrition alongside rising overweight, hypertension, and blood sugar.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if df.empty:
    st.warning("No districts match the current filters.")
    st.stop()

k1, k2, k3, k4 = st.columns(4)
with k1:
    render_kpi_card("Child Anaemia ≥40% (Severe)", f"{(df['child_anaemia'] >= 40).sum()}/{df['child_anaemia'].notna().sum()}", f"{100*(df['child_anaemia'] >= 40).mean():.1f}% of districts", variant="alert")
with k2:
    render_kpi_card("Women Anaemia ≥40% (Severe)", f"{(df['women_anaemia_all'] >= 40).sum()}/{df['women_anaemia_all'].notna().sum()}", f"{100*(df['women_anaemia_all'] >= 40).mean():.1f}% of districts", variant="alert")
with k3:
    render_kpi_card("Women Overweight/Obese", f"{df['women_overweight_obese_bmi'].mean():.1f}%", f"Underweight BMI: {df['women_underweight_bmi'].mean():.1f}%", variant="navy")
with k4:
    render_kpi_card("High BP (Women / Men)", f"{df['women_high_blood_pressure'].mean():.1f}% / {df['men_high_blood_pressure'].mean():.1f}%", "Elevated BP prevalence", variant="navy")

col1, col2 = st.columns(2)
with col1:
    st.subheader("Women's Anaemia vs. Child Anaemia")
    fig_an = px.scatter(
        df.dropna(subset=["women_anaemia_all", "child_anaemia"]),
        x="women_anaemia_all",
        y="child_anaemia",
        color="region",
        color_discrete_map=REGION_COLORS,
        hover_name="district",
        hover_data=["state_ut", "pregnant_women_anaemia"],
        labels={"women_anaemia_all": "Women's Anaemia 15–49 (%)", "child_anaemia": "Child Anaemia 6–59 mo (%)", "region": "Region"},
        template="plotly_white",
        height=430,
    )
    fig_an.add_hline(y=40, line_dash="dot", line_color=CORAL, annotation_text="WHO Severe (40%)")
    fig_an.add_vline(x=40, line_dash="dot", line_color=CORAL)
    fig_an.update_layout(margin=dict(l=10, r=10, t=20, b=10))
    st.plotly_chart(fig_an, use_container_width=True)

with col2:
    st.subheader("Double Burden Matrix (States/UTs)")
    db = (
        df.groupby(["state_ut", "region"], as_index=False)
        .agg(
            districts=("district", "count"),
            stunting=("child_stunting", "mean"),
            overweight=("women_overweight_obese_bmi", "mean"),
            bp_w=("women_high_blood_pressure", "mean"),
        )
        .dropna(subset=["stunting", "overweight"])
    )
    fig_db = px.scatter(
        db,
        x="stunting",
        y="overweight",
        size="districts",
        color="region",
        color_discrete_map=REGION_COLORS,
        text="state_ut",
        hover_data={"bp_w": ":.1f", "stunting": ":.1f", "overweight": ":.1f"},
        labels={"stunting": "Avg Child Stunting (%)", "overweight": "Avg Women Overweight/Obese (%)", "region": "Region"},
        template="plotly_white",
        height=430,
    )
    fig_db.update_traces(textposition="top center", textfont=dict(size=8.5, color=NAVY))
    fig_db.add_vline(x=30, line_dash="dash", line_color=AMBER, annotation_text="30% Stunting")
    fig_db.add_hline(y=20, line_dash="dash", line_color=AMBER, annotation_text="20% Overweight")
    fig_db.update_layout(margin=dict(l=10, r=10, t=20, b=10))
    st.plotly_chart(fig_db, use_container_width=True)

st.subheader("NCD Risk Factors by Region: Hypertension & Elevated Blood Sugar")
ncd = (
    df.groupby("region", as_index=False)
    .agg(
        w_bp=("women_high_blood_pressure", "mean"),
        m_bp=("men_high_blood_pressure", "mean"),
        w_bs=("women_high_very_high_blood_sugar", "mean"),
        m_bs=("men_high_very_high_blood_sugar", "mean"),
    )
    .sort_values("m_bp", ascending=False)
)
fig_ncd = go.Figure()
fig_ncd.add_trace(go.Bar(name="Women High BP %", x=ncd["region"], y=ncd["w_bp"], marker_color=TEAL))
fig_ncd.add_trace(go.Bar(name="Men High BP %", x=ncd["region"], y=ncd["m_bp"], marker_color=NAVY))
fig_ncd.add_trace(go.Bar(name="Women High Blood Sugar %", x=ncd["region"], y=ncd["w_bs"], marker_color="#36B5B0"))
fig_ncd.add_trace(go.Bar(name="Men High Blood Sugar %", x=ncd["region"], y=ncd["m_bs"], marker_color=CORAL))
fig_ncd.update_layout(
    barmode="group",
    template="plotly_white",
    height=380,
    yaxis_title="Unweighted District Mean (%)",
    margin=dict(l=10, r=10, t=20, b=10),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
)
st.plotly_chart(fig_ncd, use_container_width=True)
