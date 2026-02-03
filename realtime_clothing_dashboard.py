import streamlit as st
import pandas as pd
import time
from firebase_client import db
from google.cloud import firestore

# -------------------------------------------------------------
# STREAMLIT PAGE CONFIG
# -------------------------------------------------------------
st.set_page_config(
    page_title="Clothing Store Real-Time Analytics",
    page_icon="🛍️",
    layout="wide"
)

st.title("🛍️ Clothing Store Analytics (Real-Time Dashboard)")
st.markdown("""
This dashboard updates **live** whenever new data arrives in Firebase.

Each entry represents a **Customer Demand Score** predicted from ML model  
based on:
- 🏷 **Price Sensitivity (A)**
- ⭐ **Brand Strength (B)**
- ❤️ **Customer Engagement (C)**

Higher scores → higher chance customers will buy.
""")

st.divider()

# -------------------------------------------------------------
# REAL-TIME LISTENER
# -------------------------------------------------------------
latest_data = {}

def on_snapshot(col_snapshot, changes, read_time):
    global latest_data
    latest_data = {}
    for doc in col_snapshot:
        latest_data[doc.id] = doc.to_dict()

col_ref = db.collection("forcing_terms")
col_ref.on_snapshot(on_snapshot)

placeholder = st.empty()

# -------------------------------------------------------------
# REAL-TIME UPDATE LOOP
# -------------------------------------------------------------
while True:
    with placeholder.container():

        if not latest_data:
            st.warning("Waiting for real-time data from Firebase…")
            time.sleep(0.5)
            continue

        # Convert to DataFrame
        df = pd.DataFrame([
            {"ID": doc_id, 
             "Customer Demand Score": float(data.get("forcing_term", 0))}
            for doc_id, data in latest_data.items()
            if doc_id != "test_doc"  # remove test placeholder
        ])

        if df.empty:
            st.info("No valid demand scores yet. Add sample data or run your ML model.")
            time.sleep(0.5)
            continue

        # -----------------------------------------------------
        # METRICS ROW
        # -----------------------------------------------------
        col1, col2, col3 = st.columns(3)

        col1.metric("🔥 Highest Demand Score", round(df["Customer Demand Score"].max(), 4))
        col2.metric("❄️ Lowest Demand Score", round(df["Customer Demand Score"].min(), 4))
        col3.metric("📊 Average Demand Score", round(df["Customer Demand Score"].mean(), 4))

        # -----------------------------------------------------
        # TABLE
        # -----------------------------------------------------
        st.subheader("📄 Customer Demand Score Records")
        st.dataframe(df, use_container_width=True)

        # -----------------------------------------------------
        # TREND CHART
        # -----------------------------------------------------
        st.subheader("📈 Demand Trend Over Time")
        df_sorted = df.sort_values("ID")
        st.line_chart(df_sorted["Customer Demand Score"])

        # -----------------------------------------------------
        # DISTRIBUTION BAR CHART
        # -----------------------------------------------------
        st.subheader("📊 Score Distribution")
        st.bar_chart(df_sorted["Customer Demand Score"])

        st.caption("Dashboard updates every 0.5 seconds.")

    time.sleep(0.5)
