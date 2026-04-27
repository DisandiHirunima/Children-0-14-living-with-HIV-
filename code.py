import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# ─── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Children Living with HIV · Global Dashboard",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('/Users/disandihirunima/Desktop/Course work/HIV Dataset.csv');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

h1, h2, h3 {
    font-family: 'DM Serif Display', serif;
}

.main { background-color: #0d1117; }

/* Metric cards */
.metric-card {
    background: linear-gradient(135deg, #1a2332 0%, #243044 100%);
    border: 1px solid #2d4060;
    border-radius: 12px;
    padding: 20px 24px;
    text-align: center;
}
.metric-value {
    font-size: 2.2rem;
    font-weight: 600;
    color: #60a5fa;
    font-family: 'DM Serif Display', serif;
    line-height: 1.1;
}
.metric-label {
    font-size: 0.8rem;
    color: #94a3b8;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-top: 4px;
}
.metric-sub {
    font-size: 0.9rem;
    color: #f59e0b;
    margin-top: 2px;
}

/* Sidebar styling */
[data-testid="stSidebar"] {
    background: #111827;
}

/* Section headers */
.section-header {
    font-family: 'DM Serif Display', serif;
    font-size: 1.4rem;
    color: #e2e8f0;
    border-left: 4px solid #60a5fa;
    padding-left: 12px;
    margin: 24px 0 12px 0;
}

.insight-box {
    background: #1e293b;
    border: 1px solid #334155;
    border-left: 4px solid #f59e0b;
    border-radius: 8px;
    padding: 14px 18px;
    margin: 8px 0;
    color: #cbd5e1;
    font-size: 0.9rem;
    line-height: 1.6;
}
</style>
""", unsafe_allow_html=True)

# ─── Load Data ─────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv("HIV Dataset.csv")
    year_cols = [c for c in df.columns if c.isdigit()]
    
    # Melt to long format
    df_long = df.melt(
        id_vars=["REF_AREA", "REF_AREA_LABEL"],
        value_vars=year_cols,
        var_name="Year",
        value_name="Children_HIV"
    )
    df_long["Year"] = df_long["Year"].astype(int)
    df_long = df_long.dropna(subset=["Children_HIV"])
    df_long["Children_HIV"] = df_long["Children_HIV"].astype(int)
    
    # Exclude world aggregate
    df_country = df_long[df_long["REF_AREA_LABEL"] != "World"].copy()
    df_world = df_long[df_long["REF_AREA_LABEL"] == "World"].copy()
    
    return df_long, df_country, df_world, year_cols

df_long, df_country, df_world, year_cols = load_data()
all_years = sorted(df_country["Year"].unique())
all_countries = sorted(df_country["REF_AREA_LABEL"].unique())

# ─── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🌍 Dashboard Controls")
    st.markdown("---")

    year_range = st.slider(
        "📅 Year Range",
        min_value=int(min(all_years)),
        max_value=int(max(all_years)),
        value=(2000, 2024),
        step=1
    )

    selected_year = st.slider(
        "📌 Single Year (for map & ranking)",
        min_value=int(min(all_years)),
        max_value=int(max(all_years)),
        value=2023,
        step=1
    )

    st.markdown("---")
    top_n = st.selectbox("🏆 Top N Countries", [5, 10, 15, 20], index=1)

    st.markdown("---")
    compare_countries = st.multiselect(
        "🔍 Compare Specific Countries",
        options=all_countries,
        default=["South Africa", "Mozambique", "Uganda", "Kenya", "Zimbabwe"]
    )

    st.markdown("---")
    st.markdown("""
    <div style='font-size:0.75rem; color:#64748b; line-height:1.6;'>
    <b>Data Source:</b><br>
    World Bank WDI · Indicator: SH.HIV.0014<br>
    Children (0–14) living with HIV<br>
    89 countries · 1990–2024
    </div>
    """, unsafe_allow_html=True)

# ─── Title ─────────────────────────────────────────────────────────────────────
st.markdown("""
<h1 style='font-family: DM Serif Display, serif; color: #f1f5f9; font-size: 2.4rem; margin-bottom:4px;'>
    Children (0–14) Living with HIV
</h1>
<p style='color:#94a3b8; font-size:1.05rem; margin-bottom:24px;'>
    A global analysis across 89 countries · World Bank WDI · 1990–2024
</p>
""", unsafe_allow_html=True)

# ─── KPI Cards ─────────────────────────────────────────────────────────────────
world_latest = df_world[df_world["Year"] == selected_year]["Children_HIV"].values
world_prev   = df_world[df_world["Year"] == selected_year - 1]["Children_HIV"].values
world_peak   = df_world.loc[df_world["Children_HIV"].idxmax()]

top_country_row = df_country[df_country["Year"] == selected_year].nlargest(1, "Children_HIV").iloc[0]
total_latest = df_country[df_country["Year"] == selected_year]["Children_HIV"].sum()
pct_change = ((world_latest[0] - world_prev[0]) / world_prev[0] * 100) if len(world_latest) and len(world_prev) else 0

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(f"""
    <div class='metric-card'>
        <div class='metric-value'>{world_latest[0]/1e6:.2f}M</div>
        <div class='metric-label'>Global Total ({selected_year})</div>
        <div class='metric-sub'>{'▲' if pct_change>0 else '▼'} {abs(pct_change):.1f}% vs prior year</div>
    </div>""", unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class='metric-card'>
        <div class='metric-value'>{int(world_peak["Children_HIV"])/1e6:.2f}M</div>
        <div class='metric-label'>Peak Global Burden</div>
        <div class='metric-sub'>Year {int(world_peak["Year"])}</div>
    </div>""", unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class='metric-card'>
        <div class='metric-value'>{top_country_row["Children_HIV"]/1e3:.0f}K</div>
        <div class='metric-label'>Highest Burden ({selected_year})</div>
        <div class='metric-sub'>{top_country_row["REF_AREA_LABEL"]}</div>
    </div>""", unsafe_allow_html=True)

with col4:
    countries_with_data = df_country[df_country["Year"] == selected_year]["REF_AREA_LABEL"].nunique()
    st.markdown(f"""
    <div class='metric-card'>
        <div class='metric-value'>{countries_with_data}</div>
        <div class='metric-label'>Countries Reporting</div>
        <div class='metric-sub'>in {selected_year}</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ─── Tab Layout ────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(["🌐 World Map", "📈 Trends", "🏆 Country Rankings", "🔍 Country Deep Dive"])

# ─── TAB 1: World Map ──────────────────────────────────────────────────────────
with tab1:
    st.markdown(f"<div class='section-header'>Global Distribution — {selected_year}</div>", unsafe_allow_html=True)

    map_data = df_country[df_country["Year"] == selected_year]

    fig_map = px.choropleth(
        map_data,
        locations="REF_AREA",
        locationmode="ISO-3",
        color="Children_HIV",
        hover_name="REF_AREA_LABEL",
        hover_data={"Children_HIV": ":,", "REF_AREA": False},
        color_continuous_scale=[
            [0, "#0d1117"],
            [0.05, "#1e3a5f"],
            [0.2, "#1d4ed8"],
            [0.5, "#f59e0b"],
            [1.0, "#dc2626"]
        ],
        labels={"Children_HIV": "Children with HIV"},
        title=""
    )
    fig_map.update_layout(
        geo=dict(
            bgcolor="#0d1117",
            landcolor="#1e293b",
            oceancolor="#0d1117",
            showocean=True,
            showland=True,
            showframe=False,
            coastlinecolor="#334155",
            countrycolor="#334155",
        ),
        paper_bgcolor="#0d1117",
        plot_bgcolor="#0d1117",
        coloraxis_colorbar=dict(
            title="Children", tickfont=dict(color="#94a3b8"), title_font=dict(color="#94a3b8")
        ),
        margin=dict(l=0, r=0, t=10, b=0),
        height=500,
    )
    st.plotly_chart(fig_map, width='stretch')

    st.markdown("""
    <div class='insight-box'>
    💡 <b>Key Insight:</b> Sub-Saharan Africa bears the overwhelming majority of the global burden of children living with HIV.
    Southern and East African nations — particularly South Africa, Mozambique, Uganda, Kenya, and Zimbabwe — consistently
    account for over 70% of all reported cases globally.
    </div>""", unsafe_allow_html=True)

# ─── TAB 2: Trends ─────────────────────────────────────────────────────────────
with tab2:
    st.markdown("<div class='section-header'>Global & Regional Trends Over Time</div>", unsafe_allow_html=True)

    filtered = df_world[
        (df_world["Year"] >= year_range[0]) &
        (df_world["Year"] <= year_range[1])
    ]

    fig_global = go.Figure()
    fig_global.add_trace(go.Scatter(
        x=filtered["Year"], y=filtered["Children_HIV"],
        mode="lines+markers",
        name="Global Total",
        line=dict(color="#60a5fa", width=3),
        marker=dict(size=5, color="#60a5fa"),
        fill="tozeroy",
        fillcolor="rgba(96,165,250,0.1)"
    ))
    fig_global.update_layout(
        title="",
        xaxis=dict(title="Year", color="#94a3b8", gridcolor="#1e293b"),
        yaxis=dict(title="Children Living with HIV", color="#94a3b8", gridcolor="#1e293b"),
        paper_bgcolor="#0d1117",
        plot_bgcolor="#0d1117",
        font=dict(color="#94a3b8"),
        height=380,
        legend=dict(bgcolor="#1e293b", bordercolor="#334155"),
        hovermode="x unified"
    )
    st.plotly_chart(fig_global, width='stretch')

    st.markdown("<div class='section-header'>Top Countries — Trend Comparison</div>", unsafe_allow_html=True)

    top_countries_list = (
        df_country[df_country["Year"] == 2023]
        .nlargest(top_n, "Children_HIV")["REF_AREA_LABEL"].tolist()
    )
    trend_data = df_country[
        (df_country["REF_AREA_LABEL"].isin(top_countries_list)) &
        (df_country["Year"] >= year_range[0]) &
        (df_country["Year"] <= year_range[1])
    ]

    fig_trend = px.line(
        trend_data, x="Year", y="Children_HIV",
        color="REF_AREA_LABEL",
        labels={"REF_AREA_LABEL": "Country", "Children_HIV": "Children with HIV"},
        color_discrete_sequence=px.colors.qualitative.Bold
    )
    fig_trend.update_layout(
        paper_bgcolor="#0d1117", plot_bgcolor="#0d1117",
        font=dict(color="#94a3b8"),
        xaxis=dict(gridcolor="#1e293b"),
        yaxis=dict(gridcolor="#1e293b"),
        height=420,
        legend=dict(bgcolor="#1e293b", bordercolor="#334155", title="Country")
    )
    st.plotly_chart(fig_trend, width='stretch')

    st.markdown("""
    <div class='insight-box'>
    💡 <b>Key Insight:</b> The global peak was reached around 2003–2005 following the spread of HIV in the 1990s.
    Antiretroviral therapy (ART) rollout and prevention programs have driven a sustained global decline since then.
    However, several countries in Sub-Saharan Africa continue to show high and persistent numbers.
    </div>""", unsafe_allow_html=True)

# ─── TAB 3: Rankings ───────────────────────────────────────────────────────────
with tab3:
    st.markdown(f"<div class='section-header'>Country Rankings — {selected_year}</div>", unsafe_allow_html=True)

    col_a, col_b = st.columns(2)

    with col_a:
        top_data = (
            df_country[df_country["Year"] == selected_year]
            .nlargest(top_n, "Children_HIV")
            .sort_values("Children_HIV")
        )
        fig_top = go.Figure(go.Bar(
            x=top_data["Children_HIV"],
            y=top_data["REF_AREA_LABEL"],
            orientation="h",
            marker=dict(
                color=top_data["Children_HIV"],
                colorscale=[[0, "#1d4ed8"], [1, "#dc2626"]],
                showscale=False
            ),
            text=[f"{v:,}" for v in top_data["Children_HIV"]],
            textposition="outside",
            textfont=dict(color="#94a3b8", size=11)
        ))
        fig_top.update_layout(
            title=f"Top {top_n} Countries",
            paper_bgcolor="#0d1117", plot_bgcolor="#0d1117",
            font=dict(color="#94a3b8"),
            xaxis=dict(gridcolor="#1e293b", title="Children Living with HIV"),
            yaxis=dict(gridcolor="#1e293b"),
            height=420,
            margin=dict(l=10, r=80, t=40, b=40)
        )
        st.plotly_chart(fig_top, width='stretch')

    with col_b:
        # Year-over-year change
        yoy_data = df_country[df_country["Year"].isin([selected_year - 1, selected_year])]
        pivot = yoy_data.pivot(index="REF_AREA_LABEL", columns="Year", values="Children_HIV").dropna()
        pivot.columns = [str(c) for c in pivot.columns]
        yr_cur = str(selected_year)
        yr_prv = str(selected_year - 1)
        pivot["change"] = pivot[yr_cur] - pivot[yr_prv]
        pivot["pct"] = (pivot["change"] / pivot[yr_prv]) * 100

        biggest_increase = pivot.nlargest(top_n // 2, "change")[["change", "pct"]].reset_index()
        biggest_decrease = pivot.nsmallest(top_n // 2, "change")[["change", "pct"]].reset_index()

        combined = pd.concat([biggest_increase, biggest_decrease]).sort_values("change")
        colors = ["#dc2626" if v > 0 else "#22c55e" for v in combined["change"]]

        fig_yoy = go.Figure(go.Bar(
            x=combined["change"],
            y=combined["REF_AREA_LABEL"],
            orientation="h",
            marker_color=colors,
            text=[f"{v:+,.0f}" for v in combined["change"]],
            textposition="outside",
            textfont=dict(color="#94a3b8", size=10)
        ))
        fig_yoy.update_layout(
            title=f"Year-over-Year Change ({selected_year - 1}→{selected_year})",
            paper_bgcolor="#0d1117", plot_bgcolor="#0d1117",
            font=dict(color="#94a3b8"),
            xaxis=dict(gridcolor="#1e293b", title="Change in count"),
            yaxis=dict(gridcolor="#1e293b"),
            height=420,
            margin=dict(l=10, r=80, t=40, b=40)
        )
        st.plotly_chart(fig_yoy, width='stretch')

    # Table
    st.markdown(f"<div class='section-header'>Full Rankings Table — {selected_year}</div>", unsafe_allow_html=True)
    table_data = (
        df_country[df_country["Year"] == selected_year]
        .sort_values("Children_HIV", ascending=False)
        [["REF_AREA_LABEL", "Children_HIV"]]
        .reset_index(drop=True)
    )
    table_data.index += 1
    table_data.columns = ["Country", "Children Living with HIV"]
    table_data["Children Living with HIV"] = table_data["Children Living with HIV"].apply(lambda x: f"{x:,}")
    st.dataframe(table_data, width='stretch', height=300)

# ─── TAB 4: Country Deep Dive ──────────────────────────────────────────────────
with tab4:
    st.markdown("<div class='section-header'>Country Deep Dive</div>", unsafe_allow_html=True)

    if not compare_countries:
        st.info("Select countries in the sidebar to compare them here.")
    else:
        compare_data = df_country[
            (df_country["REF_AREA_LABEL"].isin(compare_countries)) &
            (df_country["Year"] >= year_range[0]) &
            (df_country["Year"] <= year_range[1])
        ]

        # Line chart
        fig_compare = px.line(
            compare_data, x="Year", y="Children_HIV",
            color="REF_AREA_LABEL",
            markers=True,
            labels={"REF_AREA_LABEL": "Country", "Children_HIV": "Children with HIV"},
            color_discrete_sequence=px.colors.qualitative.Safe
        )
        fig_compare.update_layout(
            paper_bgcolor="#0d1117", plot_bgcolor="#0d1117",
            font=dict(color="#94a3b8"),
            xaxis=dict(gridcolor="#1e293b"),
            yaxis=dict(gridcolor="#1e293b"),
            height=400,
            legend=dict(bgcolor="#1e293b", bordercolor="#334155")
        )
        st.plotly_chart(fig_compare, width='stretch')

        # Sparkline summary table
        st.markdown("<div class='section-header'>Summary Statistics</div>", unsafe_allow_html=True)
        summary_rows = []
        for country in compare_countries:
            cdf = df_country[df_country["REF_AREA_LABEL"] == country].sort_values("Year")
            if cdf.empty:
                continue
            latest = cdf.iloc[-1]["Children_HIV"]
            peak_row = cdf.loc[cdf["Children_HIV"].idxmax()]
            first_row = cdf.iloc[0]
            trend = "📉 Declining" if cdf.iloc[-1]["Children_HIV"] < cdf.iloc[-3]["Children_HIV"] else "📈 Rising"
            summary_rows.append({
                "Country": country,
                f"Latest ({int(cdf.iloc[-1]['Year'])})": f"{int(latest):,}",
                "Peak Year": int(peak_row["Year"]),
                "Peak Value": f"{int(peak_row['Children_HIV']):,}",
                "Since 1st Report": f"{int(first_row['Year'])}",
                "Trend (3yr)": trend,
            })

        if summary_rows:
            st.dataframe(pd.DataFrame(summary_rows), width='stretch')

        # Animated bar race chart (year-over-year)
        st.markdown("<div class='section-header'>Animated Bar Chart Race</div>", unsafe_allow_html=True)
        anim_data = compare_data.copy()
        fig_anim = px.bar(
            anim_data.sort_values(["Year", "Children_HIV"]),
            x="Children_HIV", y="REF_AREA_LABEL",
            animation_frame="Year",
            orientation="h",
            color="REF_AREA_LABEL",
            labels={"Children_HIV": "Children Living with HIV", "REF_AREA_LABEL": "Country"},
            color_discrete_sequence=px.colors.qualitative.Safe
        )
        fig_anim.update_layout(
            paper_bgcolor="#0d1117", plot_bgcolor="#0d1117",
            font=dict(color="#94a3b8"),
            xaxis=dict(gridcolor="#1e293b"),
            yaxis=dict(gridcolor="#1e293b"),
            height=420,
            showlegend=False
        )
        st.plotly_chart(fig_anim, width='stretch')

# ─── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("""
<p style='text-align:center; color:#475569; font-size:0.8rem;'>
    Dashboard built with Streamlit & Plotly · Data: World Bank WDI (SH.HIV.0014) ·
    5DATA004C Data Science Project Lifecycle · University of Westminster
</p>
""", unsafe_allow_html=True)
