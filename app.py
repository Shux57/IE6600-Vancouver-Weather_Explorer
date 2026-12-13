
import streamlit as st
import pandas as pd
import boto3
import plotly.express as px

# --------------------------------------------------
# 1. Page Configuration
# --------------------------------------------------

st.set_page_config(
    page_title="Vancouver Weather Explorer",
    page_icon="🌦️",
    layout="wide"
)

st.title("Vancouver Weather Explorer")
st.markdown(
    "Explore historical temperature and precipitation "
    "patterns in Vancouver from **2010 to 2025**."
)

# --------------------------------------------------
# 2. Load Data from AWS S3
# --------------------------------------------------

BUCKET_NAME = "ie6600-vancouver-weather-shuxin"
FILE_KEY = "weather/vancouver_weather_cleaned.csv"


@st.cache_data
def load_data():
    s3 = boto3.client("s3", region_name="ca-central-1")
    response = s3.get_object(
        Bucket=BUCKET_NAME,
        Key=FILE_KEY
    )
    return pd.read_csv(response["Body"])


df = load_data()
df["Date"] = pd.to_datetime(df["Date"])

# --------------------------------------------------
# 3. Sidebar Filters
# --------------------------------------------------

st.sidebar.header("Weather Filters")

year_range = st.sidebar.slider(
    "Select Year Range",
    min_value=int(df["Year"].min()),
    max_value=int(df["Year"].max()),
    value=(
        int(df["Year"].min()),
        int(df["Year"].max())
    )
)

season_order = ["Winter", "Spring", "Summer", "Fall"]

selected_seasons = st.sidebar.multiselect(
    "Select Seasons",
    options=season_order,
    default=season_order
)

filtered_df = df[
    df["Year"].between(year_range[0], year_range[1])
    & df["Season"].isin(selected_seasons)
].copy()

st.sidebar.caption(
    "Data Source: Open-Meteo Historical Weather API"
)

# Stop if filters produce no data
if filtered_df.empty:
    st.warning("No data available for the selected filters.")
    st.stop()

# --------------------------------------------------
# 4. KPI Cards
# --------------------------------------------------

st.subheader("Weather Overview")

avg_temp = filtered_df["Mean_Temp"].mean()
total_precip = filtered_df["Precipitation"].sum()
wet_days = filtered_df["Wet_Day"].sum()

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Average Temperature",
        f"{avg_temp:.1f} °C"
    )

with col2:
    st.metric(
        "Total Precipitation",
        f"{total_precip:,.1f} mm"
    )

with col3:
    st.metric(
        "Wet Days",
        f"{int(wet_days):,}"
    )

st.caption(
    f"Showing {len(filtered_df):,} daily records "
    f"from {year_range[0]} to {year_range[1]}."
)

# --------------------------------------------------
# 5. Dashboard Tabs
# --------------------------------------------------

tab1, tab2, tab3 = st.tabs([
    "Temperature Trends",
    "Precipitation",
    "Seasonal Distribution"
])

# --------------------------------------------------
# Chart 1: Annual Temperature Trend
# --------------------------------------------------

with tab1:
    st.subheader("Annual Average Temperature")

    annual_temp = (
        filtered_df.groupby("Year", as_index=False)
        ["Mean_Temp"].mean()
    )

    fig1 = px.line(
        annual_temp,
        x="Year",
        y="Mean_Temp",
        markers=True,
        labels={
            "Year": "Year",
            "Mean_Temp": "Average Temperature (°C)"
        },
        title="Annual Average Temperature in Vancouver",
        color_discrete_sequence=["#2563A6"]
    )

    fig1.update_xaxes(dtick=1)
    fig1.update_layout(
        hovermode="x unified"
    )

    st.plotly_chart(fig1, use_container_width=True)

    st.caption(
        "This chart shows the average daily temperature "
        "for each selected year and season."
    )

# --------------------------------------------------
# Chart 2: Monthly Precipitation
# --------------------------------------------------

with tab2:
    st.subheader("Monthly Precipitation")

    monthly_precip = (
        filtered_df.groupby("Month", as_index=False)
        ["Precipitation"].sum()
    )

    monthly_precip["Month_Name"] = pd.to_datetime(
        monthly_precip["Month"],
        format="%m"
    ).dt.strftime("%b")

    fig2 = px.bar(
        monthly_precip,
        x="Month_Name",
        y="Precipitation",
        labels={
            "Month_Name": "Month",
            "Precipitation": "Total Precipitation (mm)"
        },
        title="Total Precipitation by Month",
        color_discrete_sequence=["#4D91C6"]
    )

    fig2.update_layout(
        xaxis={
            "categoryorder": "array",
            "categoryarray": [
                "Jan", "Feb", "Mar", "Apr",
                "May", "Jun", "Jul", "Aug",
                "Sep", "Oct", "Nov", "Dec"
            ]
        }
    )

    st.plotly_chart(fig2, use_container_width=True)

    st.caption(
        "Monthly precipitation totals are aggregated "
        "across the selected years and seasons."
    )

# --------------------------------------------------
# Chart 3: Seasonal Temperature Distribution
# --------------------------------------------------

with tab3:
    st.subheader("Seasonal Temperature Distribution")

    fig3 = px.box(
        filtered_df,
        x="Season",
        y="Mean_Temp",
        category_orders={
            "Season": season_order
        },
        labels={
            "Season": "Season",
            "Mean_Temp": "Daily Mean Temperature (°C)"
        },
        title="Temperature Distribution by Season",
        color="Season",
        color_discrete_map={
            "Winter": "#5377B7",
            "Spring": "#64A88A",
            "Summer": "#E4A34B",
            "Fall": "#B87965"
        }
    )

    fig3.update_layout(
        showlegend=False
    )

    st.plotly_chart(fig3, use_container_width=True)

    st.caption(
        "Box plots compare the distribution of daily "
        "mean temperatures across selected seasons."
    )

# --------------------------------------------------
# 6. Data Source and Limitations
# --------------------------------------------------

st.divider()

st.subheader("About This Dashboard")

st.write(
    "This dashboard uses historical weather reanalysis "
    "data from Open-Meteo. Data is stored in a private "
    "AWS S3 bucket and loaded at runtime using boto3."
)

st.caption(
    "Data source: Open-Meteo Historical Weather API. "
    "Temperature is measured in °C and precipitation "
    "in mm. Results reflect the selected date filters."
)
