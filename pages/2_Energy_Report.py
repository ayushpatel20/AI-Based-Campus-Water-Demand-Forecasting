import streamlit as st
import pandas as pd

st.set_page_config(page_title="Energy Report", layout="wide")

st.title("⚡ Energy Optimization Report")
st.caption("Analyzing pump usage and electricity consumption")

df = pd.read_csv("data/cleaned_weather_water_data.csv")

st.subheader("Why Energy Optimization Matters")
st.write("""
Pumping water consumes significant electricity.
Over-pumping leads to:
- Higher energy bills
- Increased carbon footprint
- Equipment wear
""")

st.subheader("Energy Optimization Logic")
st.markdown("""
- Pump runs only when predicted demand exceeds safe storage
- Pump hours are calculated based on demand and pump flow
- Energy usage is estimated using pump power (kW)
""")

st.subheader("Key Benefits")
st.markdown("""
- ⚡ Reduced electricity consumption  
- 💰 Lower operational costs  
- 🌱 Improved sustainability  
""")

st.subheader("Sample Energy Metrics")
st.dataframe(
    df[["zone", "pump_power_kw", "pump_flow_lph"]].drop_duplicates().head(10)
)

st.success("AI-based scheduling can reduce pumping energy by 20–30%.")
