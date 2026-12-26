"""Page 3 — Maternal Care Continuum Funnel & C-Section Public vs Private Divide."""
import plotly.graph_objects as go
import streamlit as st

from utils.data_loader import (
    CORAL,
    NAVY,
    NAVY_LIGHT,
    TEAL,
    TEAL_LIGHT,
    apply_sidebar_filters,
    inject_custom_css,
    load_clean_data,
    render_kpi_card,
)

st.set_page_config(page_title="Maternal Care & C-Section | NFHS-5", page_icon="🤰", layout="wide")
inject_custom_css()

df_all = load_clean_data()
df = apply_sidebar_filters(df_all)

st.markdown(
    """
    <div class="hero-banner">
        <h1>Maternal Care Continuum & C-Section Divide</h1>
        <p>Identify where women drop off during pregnancy & postnatal care, and compare public vs. private Caesarean delivery rates against WHO benchmarks.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if df.empty:
    st.warning("No districts match the current filters.")
    st.stop()

cs_all = df["caesarean_births"].dropna()
cs_pub = df["public_facility_caesarean"].dropna()
cs_priv = df["private_facility_caesarean"].dropna()

k1, k2, k3, k4 = st.columns(4)
with k1:
    render_kpi_card("Early ANC → 4+ ANC Drop", f"{(df['early_antenatal_checkup'].mean() - df['four_or_more_antenatal_visits'].mean()):.1f} pp", "Gap from 1st trimester to 4+ visits", variant="navy")
with k2:
    render_kpi_card("Overall C-Section Mean", f"{cs_all.mean():.1f}%", f"{(cs_all > 15).sum()} districts > 15% (WHO ref.)", variant="alert")
with k3:
    render_kpi_card("Public Facility C-Section", f"{cs_pub.mean():.1f}%", f"n={len(cs_pub)} districts", variant="teal")
with k4:
    render_kpi_card("Private Facility C-Section", f"{cs_priv.mean():.1f}%", f"{(cs_priv > 50).sum()} districts > 50% in private!", variant="alert")

st.subheader("Maternal Care Continuum Funnel (Unweighted District Means)")
stages = [
    ("Early ANC Checkup (1st Trimester)", df["early_antenatal_checkup"].mean()),
    ("4+ Antenatal Visits", df["four_or_more_antenatal_visits"].mean()),
    ("IFA Consumed 100+ Days", df["ifa_100_days"].mean()),
    ("Institutional Births", df["institutional_births"].mean()),
    ("Maternal Postnatal Care (2 days)", df["maternal_postnatal_care"].mean()),
]
fig_f = go.Figure(
    go.Bar(
        x=[s[1] for s in stages][::-1],
        y=[s[0] for s in stages][::-1],
        orientation="h",
        marker_color=[TEAL_LIGHT, TEAL, CORAL, NAVY_LIGHT, NAVY],
        text=[f"{s[1]:.1f}%" for s in stages][::-1],
        textposition="outside",
    )
)
fig_f.update_layout(
    template="plotly_white",
    height=340,
    xaxis=dict(range=[0, 108], title="Average District Coverage (%)"),
    margin=dict(l=10, r=25, t=15, b=10),
)
st.plotly_chart(fig_f, use_container_width=True)

st.markdown("---")
st.subheader("Public vs. Private Facility C-Section Rates by State/UT")
st_cs = (
    df.groupby("state_ut", as_index=False)
    .agg(
        districts=("district", "count"),
        overall=("caesarean_births", "mean"),
        public=("public_facility_caesarean", "mean"),
        private=("private_facility_caesarean", "mean"),
    )
    .dropna(subset=["public", "private"])
    .sort_values("overall", ascending=False)
)
st_cs["gap_pp"] = st_cs["private"] - st_cs["public"]

if not st_cs.empty:
    fig_db = go.Figure()
    for _, row in st_cs.iterrows():
        fig_db.add_trace(
            go.Scatter(
                x=[row["public"], row["private"]],
                y=[row["state_ut"], row["state_ut"]],
                mode="lines",
                line=dict(color="#94A3B8", width=2.4),
                showlegend=False,
                hoverinfo="skip",
            )
        )
    fig_db.add_trace(go.Scatter(x=st_cs["public"], y=st_cs["state_ut"], mode="markers", name="Public Facility %", marker=dict(color=TEAL, size=11)))
    fig_db.add_trace(go.Scatter(x=st_cs["private"], y=st_cs["state_ut"], mode="markers", name="Private Facility %", marker=dict(color=NAVY, size=11)))
    fig_db.add_vline(x=15, line_dash="dash", line_color=CORAL, line_width=1.8, annotation_text="WHO 15% ref.")
    fig_db.update_layout(
        template="plotly_white",
        height=max(460, len(st_cs) * 23),
        xaxis=dict(range=[0, 100], title="Average District Caesarean Delivery Rate (%)"),
        yaxis=dict(autorange="reversed"),
        margin=dict(l=10, r=20, t=25, b=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="center", x=0.5),
    )
    st.plotly_chart(fig_db, use_container_width=True)

    st_disp = st_cs.copy()
    st_disp.columns = ["State/UT", "Districts", "Overall %", "Public %", "Private %", "Private − Public (pp)"]
    st.dataframe(st_disp.round(2), use_container_width=True, hide_index=True)
else:
    st.info("No states in the current filter have both public and private C-section rates reported (some small UTs suppress private-facility rates due to <25 unweighted cases).")
