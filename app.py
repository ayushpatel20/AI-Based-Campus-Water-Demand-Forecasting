import streamlit as st
import pandas as pd
import joblib
import requests
from datetime import datetime

from src.utils import pump_recommendation

# ================= PAGE CONFIG =================
st.set_page_config(
    page_title="AI-Based Water Demand Forecasting",
    layout="wide"
)

# ================= SESSION STATE =================
if "prediction" not in st.session_state:
    st.session_state.prediction = None

def reset_prediction():
    st.session_state.prediction = None

# ================= LIVE DATE & TIME =================
now = datetime.now()
st.markdown(
    f"**📅 Date:** {now.strftime('%d %B %Y')} &nbsp;&nbsp; "
    f"**📆 Day:** {now.strftime('%A')} &nbsp;&nbsp; "
    f"**🕒 Time:** {now.strftime('%H:%M:%S')}"
)

# ================= LOAD DATA =================
df = pd.read_csv("data/cleaned_weather_water_data.csv")
df["date"] = pd.to_datetime(df["date"])

model = joblib.load("models/water_demand_model.pkl")
features = joblib.load("models/model_features.pkl")

# ================= SIDEBAR =================

# ---------- 1️⃣ SELECT ZONE ----------
st.sidebar.subheader("1️⃣ Select Zone")

zone = st.sidebar.selectbox(
    "Choose Campus Zone",
    sorted(df["zone"].unique())
)

st.sidebar.divider()

# ---------- 2️⃣ SCENARIO INPUTS ----------
st.sidebar.subheader("2️⃣ Scenario Inputs")

occupancy = st.sidebar.number_input(
    "Occupancy (No. of Students)",
    0, 5000, 1000,
    on_change=reset_prediction
)

sensitivity = st.sidebar.slider(
    "Occupancy Sensitivity",
    0.0, 1.0, 0.6, 0.05,
    on_change=reset_prediction
)

exam_day = st.sidebar.checkbox(
    "Exam Day",
    on_change=reset_prediction
)

festival_day = st.sidebar.checkbox(
    "Festival / Weekend",
    on_change=reset_prediction
)

run_prediction = st.sidebar.button("🚀 Run Prediction")

st.sidebar.divider()

# ---------- 3️⃣ NAVIGATION ----------
st.sidebar.subheader("3️⃣ Navigation")

if st.sidebar.button("📊 Model Details", use_container_width=True):
    st.switch_page("pages/1_Model_Details.py")

if st.sidebar.button("⚡ Energy Report", use_container_width=True):
    st.switch_page("pages/2_Energy_Report.py")

if st.sidebar.button("📁 Data Explorer", use_container_width=True):
    st.switch_page("pages/4_Data_Explorer.py")

st.sidebar.divider()

# ---------- 4️⃣ FEEDBACK ----------
st.sidebar.subheader("4️⃣ Feedback")

if st.sidebar.button("💬 Give Feedback", use_container_width=True):
    st.switch_page("pages/3_Feedback.py")

st.sidebar.markdown("📞 **Contact:** patela93715@gmail.com")

# ================= MAIN TITLE =================
st.title("AI-Based Campus Water Operations Dashboard")
st.caption(
    "Scenario-aware forecasting using historical trends and real-time inputs."
)

# ================= FILTER DATA =================
filtered = df[df["zone"] == zone].sort_values("date")

if filtered.empty:
    st.warning("No data available for the selected zone.")
    st.stop()

latest = filtered.iloc[-1:].copy()
BASE_USAGE = filtered["usage_liters"].iloc[-1]

# ================= FEATURE ENGINEERING =================
latest["occupancy_ratio"] = min(occupancy / 3000, 1.0)

latest["usage_lag_1"] = BASE_USAGE * (1 + sensitivity * latest["occupancy_ratio"])
latest["usage_lag_7"] = (
    filtered["usage_liters"].iloc[-7]
    if len(filtered) >= 7 else BASE_USAGE
)

latest["rolling_mean_7"] = filtered["usage_liters"].tail(7).mean()
latest["rolling_mean_14"] = filtered["usage_liters"].tail(14).mean()

# ================= WEATHER FETCH =================
def fetch_weather():
    url = (
        "https://api.open-meteo.com/v1/forecast"
        "?latitude=26.4499&longitude=80.3319"
        "&daily=temperature_2m_mean,relative_humidity_2m_mean,rain_sum"
        "&forecast_days=1&timezone=auto"
    )
    data = requests.get(url, timeout=10).json()["daily"]
    return (
        data["temperature_2m_mean"][0],
        data["relative_humidity_2m_mean"][0],
        data["rain_sum"][0]
    )

temp, humidity, rain = fetch_weather()

latest["temp_mean_c"] = temp
latest["humidity"] = humidity
latest["rainfall_mm"] = rain

latest["is_exam_period"] = int(exam_day)
latest["is_fest"] = int(festival_day)
latest["dayofweek"] = latest["date"].dt.dayofweek
latest["month"] = latest["date"].dt.month

# ================= MODEL INPUT =================
X_latest = latest.drop(columns=["usage_liters", "date", "zone_name"], errors="ignore")
X_latest = pd.get_dummies(X_latest, columns=["zone"])
X_latest = X_latest.reindex(columns=features, fill_value=0)

# ================= RUN PREDICTION =================
if run_prediction:
    st.session_state.prediction = float(model.predict(X_latest)[0])

# ================= KPI SECTION =================
c1, c2, c3, c4, c5 = st.columns(5)

tank_capacity = float(latest["tank_capacity_liters"].values[0])
pump_flow = float(latest["pump_flow_lph"].values[0])
pump_power = float(latest["pump_power_kw"].values[0])

if st.session_state.prediction is not None:
    pred = st.session_state.prediction
    pump_hours = pred / pump_flow
    energy_kwh = pump_hours * pump_power
    pump_status = "ON" if pred > 0.6 * tank_capacity else "OFF"

    c1.metric("Predicted Demand (Liters)", f"{pred:,.0f}")
    c2.metric("Tank Capacity (Liters)", f"{tank_capacity:,.0f}")
    c3.metric("Pump Hours Required", f"{pump_hours:.2f}")
    c4.metric("Estimated Energy (kWh)", f"{energy_kwh:.2f}")
    c5.metric("Pump Status", pump_status)

    scenario_impact = ((pred - BASE_USAGE) / BASE_USAGE) * 100
    delta_vs_yesterday = pred - BASE_USAGE

    st.caption(f"📊 Scenario Impact: **{scenario_impact:+.2f}%**")
    st.caption(f"📈 Change vs Yesterday: **{delta_vs_yesterday:+,.0f} liters**")

st.divider()

# ================= GRAPH 1: HISTORICAL TREND =================
st.subheader("Historical Water Usage Trend")

monthly_usage = (
    filtered.set_index("date")
    .resample("ME")["usage_liters"]
    .mean()
)

st.line_chart(monthly_usage)

st.divider()

# ================= GRAPH 2: USAGE DISTRIBUTION =================
st.subheader("Water Usage Distribution")

usage_bins = pd.cut(
    filtered["usage_liters"],
    bins=[0, 20000, 28000, 40000],
    labels=["Low Usage", "Medium Usage", "High Usage"]
)

st.bar_chart(usage_bins.value_counts().sort_index())

st.divider()

# ================= GRAPH 3: WEATHER IMPACT =================
st.subheader("Weather Impact on Water Demand")

weather_view = filtered[["date", "temp_mean_c", "usage_liters"]].set_index("date")
st.line_chart(weather_view)

st.divider()

# ================= EXPLANATION =================
st.subheader("Scenario-Based Forecast Explanation")
st.write(
    """
    The system forecasts next-day water demand by combining historical usage trends
    with real-time operational scenarios such as occupancy, academic schedules,
    and weather conditions.

    Historical consumption provides a stable baseline, while scenario inputs
    adjust demand in a controlled and explainable manner. This enables realistic
    what-if analysis for campus water planning and sustainability decisions.
    """
)





