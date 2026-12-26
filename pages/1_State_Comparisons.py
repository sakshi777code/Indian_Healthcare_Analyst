"""Page 1 — State & Regional Comparisons."""
import plotly.express as px
import streamlit as st

from utils.data_loader import (
    INDICATOR_LABELS,
    NAVY,
    REGION_COLORS,
    TEAL,
    apply_sidebar_filters,
    inject_custom_css,
    load_clean_data,
    pretty_label,
)

st.set_page_config(page_title="State Comparisons | NFHS-5", page_icon="🗺️", layout="wide")
inject_custom_css()

df_all = load_clean_data()
df = apply_sidebar_filters(df_all)

st.markdown(
    """
    <div class="hero-banner">
        <h1>State & Regional Comparisons</h1>
        <p>Benchmark States/UTs against national unweighted district means across maternal, nutrition, immunization, and NCD indicators.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if df.empty:
    st.warning("No districts match the current filters.")
    st.stop()

selectable = [c for c in INDICATOR_LABELS if c in df.columns]
col_ctrl1, col_ctrl2 = st.columns([2, 1])
with col_ctrl1:
    metric = st.selectbox("Select Indicator to Compare", selectable, format_func=pretty_label, index=selectable.index("institutional_births"))
with col_ctrl2:
    sort_dir = st.radio("Sort States", ["Highest to Lowest", "Lowest to Highest"], horizontal=True)

state_agg = (
    df.groupby(["state_ut", "region"], as_index=False)
    .agg(
        districts=("district", "count"),
        mean_val=(metric, "mean"),
        min_val=(metric, "min"),
        max_val=(metric, "max"),
    )
    .dropna(subset=["mean_val"])
    .sort_values("mean_val", ascending=(sort_dir == "Lowest to Highest"))
)
nat_mean = df[metric].mean()

fig_bar = px.bar(
    state_agg,
    y="state_ut",
    x="mean_val",
    color="region",
    orientation="h",
    color_discrete_map=REGION_COLORS,
    hover_data={"districts": True, "min_val": ":.1f", "max_val": ":.1f", "mean_val": ":.2f"},
    labels={"state_ut": "", "mean_val": pretty_label(metric), "region": "Region"},
    template="plotly_white",
    height=max(520, len(state_agg) * 23),
)
fig_bar.add_vline(
    x=nat_mean,
    line_dash="dash",
    line_color=NAVY,
    line_width=2,
    annotation_text=f"Selection Mean: {nat_mean:.1f}",
    annotation_position="top right",
)
fig_bar.update_layout(margin=dict(l=10, r=20, t=30, b=10), yaxis=dict(autorange="reversed"))
st.plotly_chart(fig_bar, use_container_width=True)

st.subheader(f"Distribution Within Each Region: {pretty_label(metric)}")
fig_box = px.box(
    df.dropna(subset=[metric]),
    x="region",
    y=metric,
    color="region",
    color_discrete_map=REGION_COLORS,
    points="outliers",
    hover_data=["district", "state_ut"],
    labels={"region": "", metric: pretty_label(metric)},
    template="plotly_white",
    height=400,
)
fig_box.update_layout(showlegend=False, margin=dict(l=10, r=10, t=15, b=10))
st.plotly_chart(fig_box, use_container_width=True)

st.subheader("State/UT Summary Table")
display_tbl = state_agg.copy()
display_tbl.columns = ["State/UT", "Region", "Districts", f"Mean {pretty_label(metric)}", "Min District", "Max District"]
st.dataframe(display_tbl.round(2), use_container_width=True, hide_index=True)
st.download_button(
    "Download State Comparison (CSV)",
    data=display_tbl.to_csv(index=False).encode("utf-8"),
    file_name=f"nfhs5_state_comparison_{metric}.csv",
    mime="text/csv",
)
