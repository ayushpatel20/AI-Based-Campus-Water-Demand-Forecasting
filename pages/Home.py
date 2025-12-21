import streamlit as st
import pandas as pd
import joblib

from src.sidebar import render_sidebar
from src.utils import pump_recommendation


st.set_page_config(page_title="AI Water Forecasting", layout="wide")

# ---- Load data ----
df = pd.read_csv("data/cleaned_weather_water_data.csv")
df["date"] = pd.to_datetime(df["date"])

model = joblib.load("models/water_demand_model.pkl")
features = joblib.load("models/model_features.pkl")

zone, time_window, date_range, forecast_type = render_sidebar(
    df=df,
    show_controls=True
)

st.title("AI-Based Campus Water Operations Dashboard")

# ---- Time filter ----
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
    start_date, end_date = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])

filtered = df[
    (df["zone"] == zone) &
    (df["date"] >= start_date) &
    (df["date"] <= end_date)
]

if filtered.empty:
    st.warning("No data available for selected filters.")
    st.stop()

filtered = filtered.sort_values("date")
latest = filtered.iloc[-1:]

# ---- Model input ----
X = latest.drop(columns=["usage_liters", "date", "zone_name"])
X = pd.get_dummies(X, columns=["zone"])
X = X.reindex(columns=features, fill_value=0)
X = X.apply(pd.to_numeric, errors="coerce").fillna(0)

prediction = float(model.predict(X)[0])

tank_capacity = float(latest["tank_capacity_liters"])
pump_flow = float(latest["pump_flow_lph"])
pump_power = float(latest["pump_power_kw"])

pump_hours = prediction / pump_flow
energy_kwh = pump_hours * pump_power
pump_status = "ON" if prediction > 0.6 * tank_capacity else "OFF"

# ---- KPIs ----
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Predicted Demand (L)", f"{prediction:,.0f}")
c2.metric("Tank Capacity (L)", f"{tank_capacity:,.0f}")
c3.metric("Pump Hours", f"{pump_hours:.2f}")
c4.metric("Energy (kWh)", f"{energy_kwh:.2f}")
c5.metric("Pump Status", pump_status)

st.subheader("Historical Water Usage Trend")
monthly = (
    filtered.set_index("date")
    .resample("ME")["usage_liters"]
    .mean()
)
st.line_chart(monthly)

st.subheader("Pump Recommendation")
st.success(pump_recommendation(prediction, tank_capacity, pump_flow))
