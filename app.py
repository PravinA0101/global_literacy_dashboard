import streamlit as st
import pandas as pd
import plotly.express as px

# ── Page config ──────────────────────────────────────────
st.set_page_config(
    page_title="Global Literacy Dashboard",
    page_icon="📚",
    layout="wide"
)

# ── Load Data ─────────────────────────────────────────────
@st.cache_data
def load_data():
    literacy     = pd.read_csv("data/literacy_rates.csv")
    illiteracy   = pd.read_csv("data/illiteracy_population.csv")
    gdp_school   = pd.read_csv("data/gdp_schooling.csv")
    return literacy, illiteracy, gdp_school

literacy, illiteracy, gdp_school = load_data()

# ── Sidebar Navigation ────────────────────────────────────
st.sidebar.title("📚 Global Literacy")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigate to:",
    ["🌍 Literacy Overview",
     "💰 GDP & Schooling",
     "📉 Illiteracy & Disparities"]
)

# ── Sidebar Filters ───────────────────────────────────────
st.sidebar.markdown("---")
st.sidebar.subheader("🔽 Filters")

year_range = st.sidebar.slider(
    "Select Year Range",
    min_value=1990,
    max_value=2023,
    value=(1990, 2023)
)

regions = literacy['owid_region'].dropna().unique().tolist()
selected_regions = st.sidebar.multiselect(
    "Select Regions",
    options=regions,
    default=regions
)

# ── Apply Filters ─────────────────────────────────────────
lit_filtered = literacy[
    (literacy['year'].between(year_range[0], year_range[1])) &
    (literacy['owid_region'].isin(selected_regions))
]

ill_filtered = illiteracy[
    illiteracy['year'].between(year_range[0], year_range[1])
]

gdp_filtered = gdp_school[
    (gdp_school['year'].between(year_range[0], year_range[1])) &
    (gdp_school['owid_region'].isin(selected_regions))
]

st.sidebar.markdown("---")
st.sidebar.info("Data Source: Our World in Data")

# ══════════════════════════════════════════════════════════
# PAGE 1 — LITERACY OVERVIEW
# ══════════════════════════════════════════════════════════
if page == "🌍 Literacy Overview":

    st.title("🌍 Global Literacy Overview")
    st.markdown("Explore adult literacy trends across countries and regions from 1990 to 2023.")
    st.markdown("---")

    # ── KPI Cards ─────────────────────────────────────────
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        avg_lit = round(lit_filtered['adult_literacy_rate'].mean(), 1)
        st.metric("📖 Avg Adult Literacy", f"{avg_lit}%")

    with col2:
        avg_gap = round(lit_filtered['literacy_gender_gap'].mean(), 1)
        st.metric("⚖️ Avg Gender Gap", f"{avg_gap}%")

    with col3:
        avg_youth = round(lit_filtered['youth_literacy_avg'].mean(), 1)
        st.metric("🎓 Avg Youth Literacy", f"{avg_youth}%")

    with col4:
        countries = lit_filtered['entity'].nunique()
        st.metric("🌐 Countries Covered", countries)

    st.markdown("---")

    # ── Row 1: Global Trend + Gender Gap ──────────────────
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📈 Global Literacy Trend by Region")
        trend = (lit_filtered.groupby(['year', 'owid_region'])['adult_literacy_rate']
                 .mean().reset_index())
        fig1 = px.line(
            trend,
            x='year',
            y='adult_literacy_rate',
            color='owid_region',
            labels={
                'adult_literacy_rate': 'Literacy Rate (%)',
                'year': 'Year',
                'owid_region': 'Region'
            }
        )
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        st.subheader("⚖️ Literacy Gender Gap by Region")
        gap = (lit_filtered.groupby('owid_region')['literacy_gender_gap']
               .mean().reset_index().sort_values('literacy_gender_gap'))
        fig2 = px.bar(
            gap,
            x='literacy_gender_gap',
            y='owid_region',
            orientation='h',
            color='literacy_gender_gap',
            color_continuous_scale='RdYlGn_r',
            labels={
                'literacy_gender_gap': 'Gender Gap (%)',
                'owid_region': 'Region'
            }
        )
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("---")

    # ── Row 2: Top & Bottom Countries ─────────────────────
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🏆 Top 10 Countries by Adult Literacy")
        top10 = (lit_filtered.groupby('entity')['adult_literacy_rate']
                 .mean().reset_index()
                 .sort_values('adult_literacy_rate', ascending=False)
                 .head(10))
        fig3 = px.bar(
            top10,
            x='adult_literacy_rate',
            y='entity',
            orientation='h',
            color='adult_literacy_rate',
            color_continuous_scale='Greens',
            labels={
                'adult_literacy_rate': 'Literacy Rate (%)',
                'entity': 'Country'
            }
        )
        fig3.update_layout(yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(fig3, use_container_width=True)

    with col2:
        st.subheader("⚠️ Bottom 10 Countries by Adult Literacy")
        bottom10 = (lit_filtered.groupby('entity')['adult_literacy_rate']
                    .mean().reset_index()
                    .sort_values('adult_literacy_rate')
                    .head(10))
        fig4 = px.bar(
            bottom10,
            x='adult_literacy_rate',
            y='entity',
            orientation='h',
            color='adult_literacy_rate',
            color_continuous_scale='Reds_r',
            labels={
                'adult_literacy_rate': 'Literacy Rate (%)',
                'entity': 'Country'
            }
        )
        fig4.update_layout(yaxis={'categoryorder': 'total descending'})
        st.plotly_chart(fig4, use_container_width=True)

    st.markdown("---")

    # ── Row 3: Youth Literacy Trend ───────────────────────
    st.subheader("👦👧 Male vs Female Youth Literacy Over Time")
    youth_trend = (lit_filtered.groupby('year')[['youth_literacy_male',
                                                  'youth_literacy_female']]
                   .mean().reset_index())
    fig5 = px.line(
        youth_trend,
        x='year',
        y=['youth_literacy_male', 'youth_literacy_female'],
        labels={
            'value': 'Literacy Rate (%)',
            'year': 'Year',
            'variable': 'Gender'
        }
    )
    fig5.for_each_trace(lambda t: t.update(
        name='Male' if 'male' in t.name else 'Female'
    ))
    st.plotly_chart(fig5, use_container_width=True)

    # ══════════════════════════════════════════════════════════
# PAGE 2 — GDP & SCHOOLING
# ══════════════════════════════════════════════════════════
elif page == "💰 GDP & Schooling":

    st.title("💰 GDP & Schooling Analysis")
    st.markdown("Explore the relationship between economic output, schooling years, and literacy.")
    st.markdown("---")

    # ── KPI Cards ─────────────────────────────────────────
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        avg_gdp = round(gdp_filtered['gdp_per_capita'].mean(), 0)
        st.metric("💵 Avg GDP per Capita", f"${avg_gdp:,.0f}")

    with col2:
        avg_school = round(gdp_filtered['avg_years_schooling'].mean(), 1)
        st.metric("📚 Avg Years of Schooling", f"{avg_school} yrs")

    with col3:
        avg_edu_index = round(gdp_filtered['education_index'].mean(), 1)
        st.metric("🎓 Avg Education Index", f"{avg_edu_index}")

    with col4:
        avg_gdp_school = round(gdp_filtered['gdp_per_schooling_year'].mean(), 0)
        st.metric("📊 GDP per Schooling Year", f"${avg_gdp_school:,.0f}")

    st.markdown("---")

    # ── Row 1: Scatter + Schooling by Region ──────────────
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🔵 GDP per Capita vs Adult Literacy Rate")
        merged = gdp_filtered.merge(
            lit_filtered[['entity', 'year', 'adult_literacy_rate']],
            on=['entity', 'year'],
            how='inner'
        )
        fig1 = px.scatter(
            merged.dropna(subset=['gdp_per_capita', 'adult_literacy_rate']),
            x='adult_literacy_rate',
            y='gdp_per_capita',
            color='owid_region',
            hover_name='entity',
            opacity=0.6,
            trendline='ols',
            labels={
                'adult_literacy_rate': 'Adult Literacy Rate (%)',
                'gdp_per_capita': 'GDP per Capita (USD)',
                'owid_region': 'Region'
            }
        )
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        st.subheader("🍩 Avg Years of Schooling by Region")
        school_region = (gdp_filtered.groupby('owid_region')['avg_years_schooling']
                         .mean().reset_index()
                         .sort_values('avg_years_schooling'))
        fig2 = px.bar(
            school_region,
            x='avg_years_schooling',
            y='owid_region',
            orientation='h',
            color='avg_years_schooling',
            color_continuous_scale='Blues',
            labels={
                'avg_years_schooling': 'Avg Years of Schooling',
                'owid_region': 'Region'
            }
        )
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("---")

    # ── Row 2: GDP per Schooling Year + Education Index ───
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🏅 Top 15 Countries by GDP per Schooling Year")
        top15 = (gdp_filtered.groupby('entity')['gdp_per_schooling_year']
                 .mean().reset_index()
                 .dropna()
                 .sort_values('gdp_per_schooling_year', ascending=False)
                 .head(15))
        fig3 = px.bar(
            top15,
            x='gdp_per_schooling_year',
            y='entity',
            orientation='h',
            color='gdp_per_schooling_year',
            color_continuous_scale='Purples',
            labels={
                'gdp_per_schooling_year': 'GDP per Schooling Year (USD)',
                'entity': 'Country'
            }
        )
        fig3.update_layout(yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(fig3, use_container_width=True)

    with col2:
        st.subheader("📈 Education Index Trend by Region")
        edu_trend = (gdp_filtered.groupby(['year', 'owid_region'])['education_index']
                     .mean().reset_index())
        fig4 = px.line(
            edu_trend,
            x='year',
            y='education_index',
            color='owid_region',
            labels={
                'education_index': 'Education Index',
                'year': 'Year',
                'owid_region': 'Region'
            }
        )
        st.plotly_chart(fig4, use_container_width=True)

    st.markdown("---")

    # ── Row 3: Schooling vs Literacy Scatter ──────────────
    st.subheader("📐 Avg Years of Schooling vs Adult Literacy Rate")
    merged2 = gdp_filtered.merge(
        lit_filtered[['entity', 'year', 'adult_literacy_rate']],
        on=['entity', 'year'],
        how='inner'
    )
    fig5 = px.scatter(
        merged2.dropna(subset=['avg_years_schooling', 'adult_literacy_rate']),
        x='avg_years_schooling',
        y='adult_literacy_rate',
        color='owid_region',
        hover_name='entity',
        opacity=0.6,
        labels={
            'avg_years_schooling': 'Avg Years of Schooling',
            'adult_literacy_rate': 'Adult Literacy Rate (%)',
            'owid_region': 'Region'
        }
    )
    st.plotly_chart(fig5, use_container_width=True)

    # ══════════════════════════════════════════════════════════
# PAGE 3 — ILLITERACY & DISPARITIES
# ══════════════════════════════════════════════════════════
elif page == "📉 Illiteracy & Disparities":

    st.title("📉 Illiteracy & Disparities")
    st.markdown("Explore global illiteracy patterns, regional disparities and population trends.")
    st.markdown("---")

    # ── KPI Cards ─────────────────────────────────────────
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        avg_ill = round(ill_filtered['illiteracy_rate'].mean(), 1)
        st.metric("📉 Avg Illiteracy Rate", f"{avg_ill}%")

    with col2:
        avg_lit = round(ill_filtered['literacy_rate'].mean(), 1)
        st.metric("📖 Avg Literacy Rate", f"{avg_lit}%")

    with col3:
        max_ill = round(ill_filtered['illiteracy_rate'].max(), 1)
        st.metric("⚠️ Highest Illiteracy Rate", f"{max_ill}%")

    with col4:
        countries = ill_filtered['entity'].nunique()
        st.metric("🌐 Countries Covered", countries)

    st.markdown("---")

    # ── Row 1: World Map + Illiteracy Trend ───────────────
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🗺️ Illiteracy Rate by Country")
        latest_year = ill_filtered['year'].max()
        map_data = ill_filtered[ill_filtered['year'] == latest_year]
        fig1 = px.choropleth(
            map_data,
            locations='code',
            color='illiteracy_rate',
            hover_name='entity',
            color_continuous_scale='Reds',
            labels={'illiteracy_rate': 'Illiteracy Rate (%)'},
            title=f"Illiteracy Rate by Country ({latest_year})"
        )
        fig1.update_layout(margin=dict(l=0, r=0, t=40, b=0))
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        st.subheader("📉 Global Illiteracy Rate Over Time")
        ill_trend = (ill_filtered.groupby('year')['illiteracy_rate']
                     .mean().reset_index())
        fig2 = px.area(
            ill_trend,
            x='year',
            y='illiteracy_rate',
            color_discrete_sequence=['#EF553B'],
            labels={
                'illiteracy_rate': 'Illiteracy Rate (%)',
                'year': 'Year'
            }
        )
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("---")

    # ── Row 2: Top 10 Illiterate + Literacy vs Illiteracy ─
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("⚠️ Top 10 Countries by Illiteracy Rate")
        top_ill = (ill_filtered.groupby('entity')['illiteracy_rate']
                   .mean().reset_index()
                   .sort_values('illiteracy_rate', ascending=False)
                   .head(10))
        fig3 = px.bar(
            top_ill,
            x='illiteracy_rate',
            y='entity',
            orientation='h',
            color='illiteracy_rate',
            color_continuous_scale='Reds',
            labels={
                'illiteracy_rate': 'Illiteracy Rate (%)',
                'entity': 'Country'
            }
        )
        fig3.update_layout(yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(fig3, use_container_width=True)

    with col2:
        st.subheader("📊 Literacy vs Illiteracy Trend")
        lit_ill_trend = (ill_filtered.groupby('year')[['literacy_rate',
                                                        'illiteracy_rate']]
                         .mean().reset_index())
        fig4 = px.line(
            lit_ill_trend,
            x='year',
            y=['literacy_rate', 'illiteracy_rate'],
            labels={
                'value': 'Rate (%)',
                'year': 'Year',
                'variable': 'Type'
            }
        )
        fig4.for_each_trace(lambda t: t.update(
            name='Literacy Rate' if 'literacy' in t.name else 'Illiteracy Rate'
        ))
        st.plotly_chart(fig4, use_container_width=True)

    st.markdown("---")

    # ── Row 3: Gender Gap Deep Dive ───────────────────────
    st.subheader("⚖️ Literacy Gender Gap Deep Dive")

    col1, col2 = st.columns(2)

    with col1:
        # Top 10 countries with highest gender gap
        gap_country = (lit_filtered.groupby('entity')['literacy_gender_gap']
                       .mean().reset_index()
                       .dropna()
                       .sort_values('literacy_gender_gap', ascending=False)
                       .head(10))
        fig5 = px.bar(
            gap_country,
            x='literacy_gender_gap',
            y='entity',
            orientation='h',
            color='literacy_gender_gap',
            color_continuous_scale='RdYlGn_r',
            labels={
                'literacy_gender_gap': 'Gender Gap (Male - Female %)',
                'entity': 'Country'
            },
            title='Top 10 Countries with Highest Gender Gap'
        )
        fig5.update_layout(yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(fig5, use_container_width=True)

    with col2:
        # Gender gap trend over time
        gap_trend = (lit_filtered.groupby('year')['literacy_gender_gap']
                     .mean().reset_index())
        fig6 = px.line(
            gap_trend,
            x='year',
            y='literacy_gender_gap',
            color_discrete_sequence=['#AB63FA'],
            labels={
                'literacy_gender_gap': 'Gender Gap (%)',
                'year': 'Year'
            },
            title='Global Gender Gap Trend Over Time'
        )
        fig6.add_hline(y=0, line_dash='dash',
                       line_color='red',
                       annotation_text='No Gap Line')
        st.plotly_chart(fig6, use_container_width=True)