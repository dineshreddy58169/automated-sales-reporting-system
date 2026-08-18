import streamlit as st
import pandas as pd
import plotly.express as px
from io import BytesIO

st.set_page_config(
    page_title="Automated Sales Reporting",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Automated Sales Reporting System")
st.write("Upload sales data and generate an automated report.")

# -------------------------------
# Upload CSV
# -------------------------------

st.sidebar.header("Upload Data")

uploaded_file = st.sidebar.file_uploader(
    "Upload Sales CSV",
    type=["csv"]
)

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
else:
    df = pd.read_csv("sales_data.csv")

# -------------------------------
# Data Processing
# -------------------------------

df["Date"] = pd.to_datetime(df["Date"])

df["Profit"] = df["Sales"] - df["Cost"]

df["Profit Margin"] = (
    df["Profit"] / df["Sales"] * 100
)

# -------------------------------
# Filters
# -------------------------------

st.sidebar.header("Filters")

departments = ["All"] + sorted(
    df["Department"].unique().tolist()
)

selected_department = st.sidebar.selectbox(
    "Department",
    departments
)

if selected_department == "All":
    filtered_df = df.copy()
else:
    filtered_df = df[
        df["Department"] == selected_department
    ]

# Date filter

min_date = filtered_df["Date"].min().date()
max_date = filtered_df["Date"].max().date()

date_range = st.sidebar.date_input(
    "Date Range",
    [min_date, max_date]
)

if len(date_range) == 2:

    filtered_df = filtered_df[
        (filtered_df["Date"].dt.date >= date_range[0])
        &
        (filtered_df["Date"].dt.date <= date_range[1])
    ]

# -------------------------------
# KPI Calculations
# -------------------------------

total_sales = filtered_df["Sales"].sum()

total_cost = filtered_df["Cost"].sum()

total_profit = filtered_df["Profit"].sum()

transactions = len(filtered_df)

if total_sales > 0:
    profit_margin = (
        total_profit / total_sales
    ) * 100
else:
    profit_margin = 0

# -------------------------------
# KPI Dashboard
# -------------------------------

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "💰 Total Sales",
    f"₹{total_sales:,.0f}"
)

col2.metric(
    "💸 Total Cost",
    f"₹{total_cost:,.0f}"
)

col3.metric(
    "📈 Total Profit",
    f"₹{total_profit:,.0f}"
)

col4.metric(
    "📊 Profit Margin",
    f"{profit_margin:.2f}%"
)

st.divider()

# -------------------------------
# Charts
# -------------------------------

col1, col2 = st.columns(2)

with col1:

    st.subheader("Sales by Department")

    department_sales = (
        filtered_df
        .groupby("Department")["Sales"]
        .sum()
        .reset_index()
    )

    fig_sales = px.bar(
        department_sales,
        x="Department",
        y="Sales",
        title="Department-wise Sales"
    )

    st.plotly_chart(
        fig_sales,
        use_container_width=True
    )

with col2:

    st.subheader("Profit by Department")

    department_profit = (
        filtered_df
        .groupby("Department")["Profit"]
        .sum()
        .reset_index()
    )

    fig_profit = px.bar(
        department_profit,
        x="Department",
        y="Profit",
        title="Department-wise Profit"
    )

    st.plotly_chart(
        fig_profit,
        use_container_width=True
    )

# -------------------------------
# Sales Trend
# -------------------------------

st.subheader("📈 Sales Trend")

daily_sales = (
    filtered_df
    .groupby("Date")["Sales"]
    .sum()
    .reset_index()
)

fig_trend = px.line(
    daily_sales,
    x="Date",
    y="Sales",
    markers=True,
    title="Sales Over Time"
)

st.plotly_chart(
    fig_trend,
    use_container_width=True
)

# -------------------------------
# Data Table
# -------------------------------

st.subheader("📋 Sales Data")

display_df = filtered_df.copy()

display_df["Date"] = (
    display_df["Date"]
    .dt.strftime("%Y-%m-%d")
)

st.dataframe(
    display_df,
    use_container_width=True
)

# -------------------------------
# Excel Report
# -------------------------------

st.subheader("📥 Generate Report")

def create_excel(data):

    output = BytesIO()

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        data.to_excel(
            writer,
            index=False,
            sheet_name="Sales Data"
        )

        summary = pd.DataFrame({
            "Metric": [
                "Total Sales",
                "Total Cost",
                "Total Profit",
                "Profit Margin",
                "Transactions"
            ],

            "Value": [
                total_sales,
                total_cost,
                total_profit,
                profit_margin,
                transactions
            ]
        })

        summary.to_excel(
            writer,
            index=False,
            sheet_name="Summary"
        )

    return output.getvalue()


excel_file = create_excel(filtered_df)

st.download_button(
    label="📥 Download Excel Report",

    data=excel_file,

    file_name="automated_sales_report.xlsx",

    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)

st.success("✅ Report generated successfully!")