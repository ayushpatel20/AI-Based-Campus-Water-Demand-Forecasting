import streamlit as st
import pandas as pd
import joblib

from src.sidebar import render_sidebar
from src.utils import pump_recommendation

# ================= PAGE CONFIG =================
st.set_page_config(
    page_title="AI-Based Water Demand Forecasting",
    layout="wide"
)

# ================= LOAD DATA =================
df = pd.read_csv("data/cleaned_weather_water_data.csv")
df["date"] = pd.to_datetime(df["date"])

model = joblib.load("models/water_demand_model.pkl")
features = joblib.load("models/model_features.pkl")

# ================= SIDEBAR =================
zone, time_window, date_range, forecast_type = render_sidebar(
    df=df,
    show_controls=True
)

# ================= MAIN TITLE =================
st.title("AI-Based Campus Water Operations Dashboard")
st.caption(
    "This dashboard helps campus administrators understand water usage trends, "
    "forecast future demand, and operate pumps efficiently to save water and energy."
)

# ================= TIME WINDOW LOGIC =================
end_date = df["date"].max()

if time_window == "Past 7 Days":
    start_date = end_date - pd.Timedelta(days=7)
elif time_window == "Past 1 Month":
    start_date = end_date - pd.Timedelta(days=30)
elif time_window == "Past 3 Months":
    start_date = end_date - pd.Timedelta(days=90)
elif time_window == "Past 6 Months":
    start_date = end_date - pd.Timedelta(days=180)
else:
    start_date = pd.to_datetime(date_range[0])
    end_date = pd.to_datetime(date_range[1])

# ================= FILTER DATA =================
filtered = df[
    (df["zone"] == zone) &
    (df["date"] >= start_date) &
    (df["date"] <= end_date)
].copy()

# ---- SAFETY CHECK (VERY IMPORTANT) ----
if filtered.empty:
    st.warning("No data available for the selected zone and date range.")
    st.stop()

filtered = filtered.sort_values("date")
latest = filtered.iloc[-1:].copy()

# ================= MODEL INPUT =================
X_latest = latest.drop(columns=["usage_liters", "date", "zone_name"])
X_latest = pd.get_dummies(X_latest, columns=["zone"])
X_latest = X_latest.reindex(columns=features, fill_value=0)
X_latest = X_latest.apply(pd.to_numeric, errors="coerce").fillna(0)

prediction = float(model.predict(X_latest)[0])

# ================= OPERATION METRICS =================
tank_capacity = float(latest["tank_capacity_liters"].values[0])
pump_flow = float(latest["pump_flow_lph"].values[0])
pump_power = float(latest["pump_power_kw"].values[0])

pump_hours = prediction / pump_flow
energy_kwh = pump_hours * pump_power
pump_status = "ON" if prediction > 0.6 * tank_capacity else "OFF"

# ================= KPI SECTION =================
c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Predicted Demand (Liters)", f"{prediction:,.0f}")
c2.metric("Tank Capacity (Liters)", f"{tank_capacity:,.0f}")
c3.metric("Pump Hours Required", f"{pump_hours:.2f}")
c4.metric("Estimated Energy (kWh)", f"{energy_kwh:.2f}")
c5.metric("Pump Status", pump_status)

if pump_status == "ON":
    st.warning("⚠ Pump needs to operate to meet expected demand.")
else:
    st.success("✅ Available storage is sufficient. Pump can remain OFF.")

st.divider()

# ================= HISTORICAL USAGE =================
st.subheader("Historical Water Usage Trend")
st.write(
    "📌 **Purpose:** Shows how water usage has changed over time.\n\n"
    "📊 **Graph:** Time vs average water consumption.\n\n"
    "🧠 **Insight:** Rising trends indicate increasing demand."
)

monthly_usage = (
    filtered.set_index("date")
    .resample("ME")["usage_liters"]   # FIXED: 'M' → 'ME'
    .mean()
)

st.line_chart(monthly_usage)

st.divider()

# ================= USAGE DISTRIBUTION =================
st.subheader("Water Usage Distribution")
st.write(
    "📌 **Purpose:** Shows how often water demand is low, medium, or high.\n\n"
    "📊 **Graph:** Number of days in each usage category."
)

usage_bins = pd.cut(
    filtered["usage_liters"],
    bins=[0, 20000, 28000, 40000],
    labels=["Low Usage", "Medium Usage", "High Usage"]
)

st.bar_chart(usage_bins.value_counts().sort_index())

st.divider()

# ================= WEATHER IMPACT =================
st.subheader("Weather Impact on Water Demand")
st.write(
    "📌 **Purpose:** Explains how temperature affects water usage.\n\n"
    "📊 **Graph:** Temperature vs water consumption trends."
)

weather_view = filtered[["date", "temp_mean_c", "usage_liters"]].set_index("date")
st.line_chart(weather_view)

st.divider()

# ================= FORECAST =================
def forecast_next_days(model, last_row, features, days=7):
    preds = []
    temp = last_row.copy()

    for _ in range(days):
        X = temp.drop(columns=["usage_liters", "date", "zone_name"])
        X = pd.get_dummies(X, columns=["zone"])
        X = X.reindex(columns=features, fill_value=0)
        X = X.apply(pd.to_numeric, errors="coerce").fillna(0)

        pred = float(model.predict(X)[0])
        preds.append(pred)
        temp["usage_liters"] = pred

    return preds

st.subheader("Forecasted Water Demand")
st.write(
    "📌 **Purpose:** Predicts future water demand to plan pump operations in advance."
)

if forecast_type == "Next 7 Days":
    forecast_values = forecast_next_days(model, latest.copy(), features, 7)
    forecast_dates = pd.date_range(start=latest["date"].values[0], periods=7)
else:
    forecast_values = [prediction]
    forecast_dates = [latest["date"].values[0]]

forecast_df = pd.DataFrame(
    {"Predicted Water Usage (Liters)": forecast_values},
    index=forecast_dates
)

st.line_chart(forecast_df)

st.divider()

# ================= PUMP RECOMMENDATION =================
st.subheader("Pump Scheduling Recommendation")
st.success(pump_recommendation(prediction, tank_capacity, pump_flow))

st.divider()

# ================= SYSTEM EXPLANATION =================
st.subheader("How This System Works")
st.write(
    "The system analyzes historical water usage, weather conditions, occupancy, "
    "and academic schedules to forecast demand. Based on predictions, it decides "
    "pump operation and estimates energy usage for sustainable campus water management."
)
