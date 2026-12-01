import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
from pathlib import Path

# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="Smadhan Squad",
    page_icon="🌊",
    layout="wide"
)

# --------------------------------
# CUSTOM CSS
# --------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #0b1220;
    color: white;
}

[data-testid="stSidebar"] {
    background-color: #111c30;
}

.metric-box {
    background-color: #17263d;
    padding: 22px;
    border-radius: 12px;
    border: 1px solid #263c5b;
}

.metric-title {
    color: #a9bbd3;
    font-size: 14px;
}

.metric-value {
    color: white;
    font-size: 28px;
    font-weight: bold;
}

.risk-box {
    background-color: #443719;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #a87923;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------
# DATASET LOADING
# --------------------------------

DATA_FILE = Path(__file__).parent / "rainfall_analysis.csv"

# @st.cache_data
def load_rainfall_data(file_path):
    data = pd.read_csv(file_path)

    required_columns = [
        "District",
        "Station",
        "Data Acquisition Time",
        "Telemetry Hourly Rainfall (mm)"
    ]

    missing_columns = [col for col in required_columns if col not in data.columns]
    if missing_columns:
        raise ValueError(
            "CSV mein required columns nahi mile: " + ", ".join(missing_columns)
        )

    data["Data Acquisition Time"] = pd.to_datetime(
        data["Data Acquisition Time"],
        dayfirst=True,
        errors="coerce"
    )

    data["Telemetry Hourly Rainfall (mm)"] = pd.to_numeric(
        data["Telemetry Hourly Rainfall (mm)"],
        errors="coerce"
    )

    # Negative rainfall physically valid nahi hoti; analysis mein exclude karte hain.
    data.loc[data["Telemetry Hourly Rainfall (mm)"] < 0,
             "Telemetry Hourly Rainfall (mm)"] = pd.NA

    data["District"] = data["District"].astype("string").str.strip()
    data["Station"] = data["Station"].astype("string").str.strip()

    return data


rainfall_data = None
dataset_error = None

if DATA_FILE.exists():
    try:
        rainfall_data = load_rainfall_data(DATA_FILE)
    except Exception as error:
        dataset_error = str(error)


# --------------------------------
# SIDEBAR
# --------------------------------

st.sidebar.title("🌊 SMADHAN SQUAD")
st.sidebar.write("DISASTER MANAGEMENT SYSTEM")
st.sidebar.markdown("---")

menu = st.sidebar.radio(
    "MAIN MENU",
    [
        "Dashboard",
        "Live Monitoring",
        "Flood Prediction",
        "GIS Map",
        "Emergency Alerts",
        "About Project"
    ]
)

st.sidebar.markdown("---")
st.sidebar.caption("Prototype | Historical rainfall dataset")


# --------------------------------
# DASHBOARD
# --------------------------------

if menu == "Dashboard":

    st.title("🌧️ Flash Flood Monitoring")
    st.write("AI-Based Flash Flood Prediction for Hilly Regions")

    st.markdown("---")
    st.subheader("Historical Rainfall Dataset Overview")

    if dataset_error:
        st.error("Dataset load nahi ho paya: " + dataset_error)
    elif rainfall_data is None:
        st.error(
            "rainfall_analysis.csv file nahi mili. "
            "Is file ko app.py ke same project folder mein rakhein."
        )
    else:
        rainfall_col = "Telemetry Hourly Rainfall (mm)"
        valid_rainfall = rainfall_data[rainfall_col].dropna()
        valid_dates = rainfall_data["Data Acquisition Time"].dropna()

        total_records = len(rainfall_data)
        average_rainfall = valid_rainfall.mean() if not valid_rainfall.empty else 0
        median_rainfall = valid_rainfall.median() if not valid_rainfall.empty else 0
        maximum_rainfall = valid_rainfall.max() if not valid_rainfall.empty else 0
        district_count = rainfall_data["District"].nunique()
        station_count = rainfall_data["Station"].nunique()

        # Existing dark-blue metric card style retained.
        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown(f"""
            <div class="metric-box">
            <div class="metric-title">📊 TOTAL RAINFALL RECORDS</div>
            <div class="metric-value">{total_records:,}</div>
            <p>Historical observations</p>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown(f"""
            <div class="metric-box">
            <div class="metric-title">🌧️ AVERAGE RAINFALL</div>
            <div class="metric-value">{average_rainfall:.2f} mm</div>
            <p>Valid readings only</p>
            </div>
            """, unsafe_allow_html=True)

        with col3:
            st.markdown(f"""
            <div class="metric-box">
            <div class="metric-title">⛈️ MAXIMUM RECORDED RAINFALL</div>
            <div class="metric-value">{maximum_rainfall:.2f} mm</div>
            <p>Highest value in the dataset</p>
            </div>
            """, unsafe_allow_html=True)

        st.caption(
            f"Dataset coverage: {valid_dates.min():%d %b %Y} to "
            f"{valid_dates.max():%d %b %Y} | "
            f"{district_count} districts | {station_count} stations | "
            f"{rainfall_data[rainfall_col].isna().sum():,} missing rainfall readings excluded from statistics."
        )

        st.markdown("---")

        # Median is used for district comparison to reduce the influence
        # of unusually large or repeated extreme readings.
        st.subheader("District-wise Rainfall Analysis")
        district_summary = (
            rainfall_data.dropna(subset=["District", rainfall_col])
            .groupby("District")[rainfall_col]
            .median()
            .sort_values(ascending=False)
            .rename("Median hourly rainfall (mm)")
        )

        if not district_summary.empty:
            st.bar_chart(district_summary)
            st.caption(
                "District comparison uses median hourly rainfall (mm), "
                "which is less affected by unusually high individual readings."
            )
        else:
            st.info("District-wise chart ke liye valid rainfall data available nahi hai.")

        st.markdown("---")

        left, right = st.columns(2)

        with left:
            st.subheader("Station-wise Rainfall Analysis")
            station_summary = (
                rainfall_data.dropna(subset=["Station", rainfall_col])
                .groupby("Station")[rainfall_col]
                .median()
                .sort_values(ascending=False)
                .head(15)
                .rename("Median rainfall (mm)")
            )

            if not station_summary.empty:
                st.bar_chart(station_summary)
                st.caption("Top 15 stations by median recorded hourly rainfall.")
            else:
                st.info("Station-wise data available nahi hai.")

        with right:
            st.subheader("Rainfall Trend")
            trend_data = rainfall_data.dropna(
                subset=["Data Acquisition Time", rainfall_col]
            ).copy()

            if not trend_data.empty:
                trend_data["Date"] = trend_data["Data Acquisition Time"].dt.date
                daily_trend = (
                    trend_data.groupby("Date")[rainfall_col]
                    .mean()
                    .rename("Average hourly rainfall (mm)")
                )
                st.line_chart(daily_trend)
                st.caption(
                    "Daily average of available hourly station readings. "
                    "This is historical data, not live monitoring."
                )
            else:
                st.info("Trend graph ke liye valid date aur rainfall data nahi hai.")

        st.markdown("---")
        st.subheader("Dataset Summary")
        summary_col1, summary_col2, summary_col3 = st.columns(3)
        summary_col1.metric("Median Rainfall", f"{median_rainfall:.2f} mm")
        summary_col2.metric("Districts Covered", f"{district_count}")
        summary_col3.metric("Stations Covered", f"{station_count}")

        st.info(
            "Data note: Dashboard historical rainfall telemetry ko analyze karta hai. "
            "Dataset ke unusually high/repeated readings ko source metadata se verify "
            "karna baaki hai; isliye maximum value ko validated flood threshold na samjhein."
        )

    st.markdown("---")
    st.subheader("System Features")

    a, b, c = st.columns(3)
    a.info("📡 Multi-source Data")
    b.info("🤖 AI/ML Risk Engine")
    c.info("🗺️ GIS Visualization")


# --------------------------------
# LIVE MONITORING
# --------------------------------

elif menu == "Live Monitoring":

    st.title("📡 Live Environmental Monitoring")
    st.info("Sample environmental measurements")

    col1, col2, col3 = st.columns(3)
    col1.metric("Rainfall", "45 mm")
    col2.metric("River Level", "3.2 m")
    col3.metric("Soil Moisture", "75%")

    st.warning(
        "Live sensor integration is not connected yet. "
        "These values are illustrative sample data, not live readings."
    )


# --------------------------------
# FLOOD PREDICTION
# --------------------------------

elif menu == "Flood Prediction":

    st.title("🤖 AI-Based Flood Prediction")
    st.write("Enter environmental conditions to analyze flood risk.")

    col1, col2 = st.columns(2)

    with col1:
        rainfall = st.number_input(
            "Rainfall (mm)",
            min_value=0.0,
            max_value=500.0,
            value=45.0,
            key="flood_rainfall"
        )

        river = st.number_input(
            "River Water Level (m)",
            min_value=0.0,
            max_value=30.0,
            value=3.2,
            key="flood_river"
        )

    with col2:
        soil = st.slider(
            "Soil Moisture (%)",
            min_value=0,
            max_value=100,
            value=75,
            key="flood_soil"
        )

    if st.button("Analyze Flood Risk"):

        risk_score = 0

        if rainfall >= 100:
            risk_score += 2
        elif rainfall >= 50:
            risk_score += 1

        if river >= 5:
            risk_score += 2
        elif river >= 3:
            risk_score += 1

        if soil >= 80:
            risk_score += 2
        elif soil >= 60:
            risk_score += 1

        st.subheader("Flood Risk Analysis")

        if risk_score >= 4:
            st.error("🔴 HIGH FLOOD RISK")
        elif risk_score >= 2:
            st.warning("🟡 MODERATE FLOOD RISK")
        else:
            st.success("🟢 LOW FLOOD RISK")

        st.progress(risk_score / 6)
        st.write("Risk Score:", risk_score, "/ 6")

        st.caption(
            "Demo rule-based calculation only. "
            "This is not an actual AI/ML prediction or official flood warning."
        )


# --------------------------------
# GIS MAP
# --------------------------------

elif menu == "GIS Map":

    st.title("🗺️ GIS Flood Risk Map")
    st.write("Illustrative flood-risk locations in Uttarakhand")

    flood_map = folium.Map(
        location=[30.0668, 79.0193],
        zoom_start=7,
        tiles="OpenStreetMap"
    )

    locations = [
        {
            "name": "Dehradun",
            "lat": 30.3165,
            "lon": 78.0322,
            "risk": "Low",
            "color": "green"
        },
        {
            "name": "Rishikesh",
            "lat": 30.0869,
            "lon": 78.2676,
            "risk": "Moderate",
            "color": "orange"
        },
        {
            "name": "Joshimath",
            "lat": 30.5667,
            "lon": 79.5667,
            "risk": "High",
            "color": "red"
        }
    ]

    for place in locations:
        folium.Marker(
            location=[place["lat"], place["lon"]],
            popup=(
                place["name"] + " - " + place["risk"] + " Risk (Demo)"
            ),
            tooltip=place["name"],
            icon=folium.Icon(color=place["color"])
        ).add_to(flood_map)

    st_folium(flood_map, width=1100, height=550)

    st.warning(
        "Demo map only. Risk levels are illustrative, "
        "not actual flood warnings."
    )


# --------------------------------
# EMERGENCY ALERTS
# --------------------------------

elif menu == "Emergency Alerts":

    st.title("🚨 Emergency Alert Center")
    st.warning("No official emergency notification is being sent.")
    st.info("Emergency alert module is under development.")

    st.subheader("Safety Instructions")
    st.write("1. Move towards higher ground.")
    st.write("2. Stay away from rivers and streams.")
    st.write("3. Follow official government alerts.")
    st.write("4. Keep emergency supplies ready.")
    st.write("5. Do not cross flooded roads.")


# --------------------------------
# ABOUT PROJECT
# --------------------------------

elif menu == "About Project":

    st.title("About Smadhan Squad")

    st.subheader(
        "Flash Flood Prediction for Hilly Regions "
        "Using Multi-Source Data"
    )

    st.write("Domain: Disaster Management")

    st.subheader("Technologies Used")
    st.write("""
    - Python
    - Pandas
    - NumPy
    - Streamlit
    - Folium / Leaflet GIS
    - SQLite
    - Machine Learning (planned integration)
    """)

    st.subheader("Project Objective")
    st.write("""
    To analyze multiple environmental data sources
    such as rainfall, river water level and soil moisture
    to support early identification of potential
    flash flood risks in hilly regions.
    """)

    st.info(
        "This application is currently a prototype. "
        "The Dashboard uses historical rainfall data; "
        "Live Monitoring and Flood Prediction are demo modules."
    )

# Run with: streamlit run app.py
