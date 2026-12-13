import streamlit as st
import pandas as pd
import boto3

st.set_page_config(
    page_title="Vancouver Weather Explorer",
    layout="wide"
)

st.title("Vancouver Weather Explorer")

st.write(
    "Exploring Vancouver's historical temperature "
    "and precipitation patterns from 2010 to 2025."
)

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

st.success("Weather data loaded successfully from AWS S3!")

selected_year = st.selectbox(
    "Choose a year",
    sorted(df["Year"].unique())
)

filtered_df = df[df["Year"] == selected_year]

st.subheader("Daily Mean Temperature")

st.line_chart(
    filtered_df.set_index("Date")["Mean_Temp"]
)

st.caption(f"Showing weather data for {selected_year}.")