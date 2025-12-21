import streamlit as st
import pandas as pd

st.set_page_config(page_title="Data Explorer", layout="wide")

st.title("📁 Data Explorer")
st.caption("Explore the cleaned dataset used for AI-based water demand forecasting")

# ================= LOAD DATA =================
df = pd.read_csv("data/cleaned_weather_water_data.csv")
df["date"] = pd.to_datetime(df["date"])

# ================= DATA OVERVIEW =================
st.subheader("Dataset Overview")

c1, c2, c3 = st.columns(3)
c1.metric("Total Rows", df.shape[0])
c2.metric("Total Columns", df.shape[1])
c3.metric("Date Range", f"{df['date'].min().date()} → {df['date'].max().date()}")

st.divider()

# ================= COLUMN INFO =================
st.subheader("Column Information")
st.dataframe(
    pd.DataFrame({
        "Column Name": df.columns,
        "Data Type": df.dtypes.astype(str)
    })
)

st.divider()

# ================= FILTERS =================
st.subheader("Filter Data")

zone_filter = st.multiselect(
    "Select Zone(s)",
    options=sorted(df["zone"].unique()),
    default=sorted(df["zone"].unique())
)

date_range = st.date_input(
    "Select Date Range",
    [df["date"].min(), df["date"].max()]
)

filtered_df = df[
    (df["zone"].isin(zone_filter)) &
    (df["date"] >= pd.to_datetime(date_range[0])) &
    (df["date"] <= pd.to_datetime(date_range[1]))
]

st.divider()

# ================= ROW PREVIEW =================
st.subheader("Preview Data")

row_option = st.selectbox(
    "Select number of rows to display",
    [10, 25, 50, 100]
)

st.dataframe(filtered_df.head(row_option))

st.divider()

# ================= DOWNLOAD =================
st.subheader("Download Sample Data")

csv_data = filtered_df.head(row_option).to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇ Download CSV Sample",
    data=csv_data,
    file_name="water_data_sample.csv",
    mime="text/csv"
)

st.divider()

# ================= EXPLANATION =================
st.subheader("How to Use This Page")
st.write(
    "This page allows users to safely inspect the cleaned dataset used for "
    "training and forecasting. Filters help focus on specific zones or time periods "
    "without exposing raw or unprocessed data."
)

st.info("This dataset has already undergone cleaning, outlier treatment, and feature validation.")
