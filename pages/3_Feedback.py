import streamlit as st

st.set_page_config(page_title="Feedback", layout="wide")

st.title("💬 Feedback & Suggestions")
st.caption("Help us improve campus water management")

name = st.text_input("Your Name (optional)")
role = st.selectbox("Your Role", ["Student", "Faculty", "Facility Staff", "Other"])
feedback = st.text_area("Share your feedback or observations")

if st.button("Submit Feedback"):
    st.success("Thank you! Your feedback has been recorded.")

st.subheader("Contact Information")
st.write("📩 Email: ptela93715@gmail.com")
st.write("🔗 LinkedIn:https://www.linkedin.com/in/ayush-patel-628a55279/")

st.info("Feedback helps refine predictions and improve operational efficiency.")
