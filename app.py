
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
annual_precip = (
    filtered_df.groupby("Year")["Precipitation"]
    .sum()
)
avg_annual_precip = annual_precip.mean()
wet_days = filtered_df["Wet_Day"].sum()

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Average Temperature",
        f"{avg_temp:.1f} °C"
    )

with col2:
    st.metric(
        "Average Annual Precipitation",
        f"{avg_annual_precip:,.1f} mm"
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
    st.subheader("Average Monthly Precipitation")

    # Total precipitation for each year and month
    year_month_precip = (
        filtered_df.groupby(
            ["Year", "Month"],
            as_index=False
        )["Precipitation"].sum()
    )

    # Average monthly precipitation across selected years
    monthly_precip = (
        year_month_precip.groupby(
            "Month",
            as_index=False
        )["Precipitation"].mean()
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
            "Precipitation": "Average Monthly Precipitation (mm)"
        },
        title="Average Monthly Precipitation in Vancouver",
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
        "Each bar represents the average monthly "
        "precipitation total across the selected years. "
        "Only months included in the selected seasons "
        "are displayed."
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
# 6. Key Insights
# --------------------------------------------------

st.divider()
st.subheader("Key Insights")

st.write(
    "The following insights are automatically generated "
    "based on the selected years and seasons."
)

# Annual average temperatures
annual_avg = (
    filtered_df.groupby("Year")["Mean_Temp"]
    .mean()
)

# Monthly average daily precipitation
monthly_avg_precip = (
    filtered_df.groupby("Month")["Precipitation"]
    .mean()
)

month_names = {
    1: "January", 2: "February", 3: "March",
    4: "April", 5: "May", 6: "June",
    7: "July", 8: "August", 9: "September",
    10: "October", 11: "November", 12: "December"
}

if len(annual_avg) >= 2:
    warmest_year = int(annual_avg.idxmax())
    coolest_year = int(annual_avg.idxmin())

    st.markdown(
        f"**Warmest selected year:** {warmest_year}, "
        f"with an average temperature of "
        f"{annual_avg.max():.1f} °C."
    )

    st.markdown(
        f"**Coolest selected year:** {coolest_year}, "
        f"with an average temperature of "
        f"{annual_avg.min():.1f} °C."
    )
else:
    st.markdown(
        f"**Average temperature:** "
        f"{annual_avg.iloc[0]:.1f} °C "
        f"for the selected year and seasons."
    )

# Wettest calendar month based on average daily precipitation
wettest_month = int(monthly_avg_precip.idxmax())

st.markdown(
    f"**Wettest selected calendar month:** "
    f"{month_names[wettest_month]}, "
    f"with an average daily precipitation of "
    f"{monthly_avg_precip.max():.1f} mm."
)

st.info(
    "These findings describe the filtered historical "
    "weather data and do not necessarily indicate "
    "long-term climate change."
)


# --------------------------------------------------
# 7. Data Source and Limitations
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
