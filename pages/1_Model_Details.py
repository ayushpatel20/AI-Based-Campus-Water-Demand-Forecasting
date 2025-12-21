import streamlit as st

st.set_page_config(page_title="Model Details", layout="wide")

st.title("📊 Model Details")
st.caption("Understanding how the AI model forecasts water demand")

st.subheader("Model Overview")
st.write("""
This project uses a **machine learning regression model (XGBoost)** to forecast
campus water demand.

The model learns patterns from:
- Historical water usage
- Weather conditions (temperature, rainfall, humidity)
- Occupancy and academic indicators
""")

st.subheader("Why XGBoost?")
st.markdown("""
- Handles non-linear relationships effectively  
- Works well with tabular data  
- High accuracy with limited training time  
- Widely used in real-world industry applications  
""")

st.subheader("Forecasting Strategy")
st.write("""
The system uses **recursive forecasting**:
- Predicts next-day demand
- Uses that prediction as input for subsequent days
- Enables realistic 7-day forecasting
""")

st.subheader("Model Outputs")
st.markdown("""
- Predicted water demand (liters)
- Pump operation status (ON / OFF)
- Estimated energy usage (kWh)
""")

