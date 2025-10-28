import streamlit as st
import pandas as pd
import plotly.express as px

st.title("📊 Event Planning Dashboard")

# Upload Excel File
uploaded_file = st.file_uploader("Upload your Excel file", type=["xlsx"])

if uploaded_file is not None:
    # Load all sheets
    sheets = pd.read_excel(uploaded_file, sheet_name=None)

    # Show available sheets
    st.write("📑 Sheets found:", list(sheets.keys()))

    # Extract each sheet
    sheet1 = sheets[list(sheets.keys())[0]]  # Event Details
    sheet2 = sheets[list(sheets.keys())[1]]  # Cost & Vendor
    sheet3 = sheets[list(sheets.keys())[2]]  # Feedback

    # Clean column names
    sheet1.columns = sheet1.columns.str.strip().str.lower()
    sheet2.columns = sheet2.columns.str.strip().str.lower()
    sheet3.columns = sheet3.columns.str.strip().str.lower()

    # Merge all sheets on event_id
    merged_df = sheet1.merge(sheet2, on="event_id", how="left")
    merged_df = merged_df.merge(sheet3, on="event_id", how="left")

    # ✅ Add Total Budget
    merged_df["total_budget"] = merged_df["estimated_cost"].fillna(0) + merged_df["actual_cost"].fillna(0)

    # Sidebar filters
    st.sidebar.header("🔎 Filters")

    if "category" in merged_df.columns:
        selected_category = st.sidebar.selectbox("Select Event Category", merged_df["category"].dropna().unique())
        merged_df = merged_df[merged_df["category"] == selected_category]

    if "vendor_name" in merged_df.columns:
        selected_vendor = st.sidebar.selectbox("Select Vendor", merged_df["vendor_name"].dropna().unique())
        merged_df = merged_df[merged_df["vendor_name"] == selected_vendor]

    # Show merged data
    st.subheader("📑 Merged Event Data with Budget")
    st.dataframe(merged_df[["event_id", "event_name", "category", "vendor_name",
                            "estimated_cost", "actual_cost", "total_budget"]])

    # Charts
    st.subheader("📊 Budget Analysis")

    if not merged_df.empty:
        # Estimated vs Actual
        fig1 = px.bar(merged_df, x="event_name", y=["estimated_cost", "actual_cost"],
                      title="Estimated vs Actual Cost", barmode="group")
        st.plotly_chart(fig1)

        # Total Budget
        fig2 = px.bar(merged_df, x="event_name", y="total_budget",
                      title="Predicted Total Budget per Event", color="event_name",
                      text="total_budget")
        st.plotly_chart(fig2)

    else:
        st.warning("⚠️ No data available for the selected filters.")
