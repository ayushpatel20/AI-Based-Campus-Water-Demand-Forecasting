import streamlit as st

def render_sidebar(df=None, show_controls=False):
    st.sidebar.title("Navigation")

    # Home (NO switch_page for app.py)
    st.sidebar.markdown("🏠 **Home**")

    st.sidebar.divider()

    # Pages (ONLY pages/)
    if st.sidebar.button("📊 Model Details", use_container_width=True):
        st.switch_page("pages/1_Model_Details.py")

    if st.sidebar.button("⚡ Energy Report", use_container_width=True):
        st.switch_page("pages/2_Energy_Report.py")

    if st.sidebar.button("📁 Data Explorer", use_container_width=True):
        st.switch_page("pages/4_Data_Explorer.py")

    zone = time_window = date_range = forecast_type = None

    if show_controls and df is not None:
        st.sidebar.divider()
        st.sidebar.subheader("Controls")

        zone = st.sidebar.selectbox(
            "Select Zone",
            sorted(df["zone"].unique())
        )

        time_window = st.sidebar.selectbox(
            "Select Time Period",
            [
                "Custom Range",
                "Past 7 Days",
                "Past 1 Month",
                "Past 3 Months",
                "Past 6 Months"
            ]
        )

        date_range = st.sidebar.date_input(
            "Custom Date Range",
            [df["date"].min(), df["date"].max()]
        )

        forecast_type = st.sidebar.radio(
            "Forecast Type",
            ["Next Day", "Next 7 Days"]
        )

    st.sidebar.divider()

    if st.sidebar.button("💬 Feedback", use_container_width=True):
        st.switch_page("pages/3_Feedback.py")

    st.sidebar.markdown("📞 **Contact:** patela93715@gmail.com")

    return zone, time_window, date_range, forecast_type
