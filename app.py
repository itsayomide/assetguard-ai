import streamlit as st
import pandas as pd
import plotly.express as px

from services.forecast import build_market_history, forecast_rent
from services.investment import (
    analyze_investment,
    generate_insight,
    generate_key_reasons,
    build_scenarios,
    build_comparison_results,
)
from services.pdf_report import generate_pdf
from services.market_data import get_market_data

st.set_page_config(page_title="AssetGuard AI", layout="wide")

# =========================================================
# HEADER
# =========================================================
st.title("🏠 AssetGuard AI")
st.caption(
    "AI-powered real estate investment analyzer for cash flow, ROI, risk, rent forecasting, comparison, and reporting."
)

# =========================================================
# SIDEBAR: LOCATION-BASED ANALYSIS
# =========================================================
st.sidebar.header("📍 Location-Based Analysis")

selected_city = st.sidebar.selectbox(
    "Choose Market",
    ["Toronto", "Calgary", "Vancouver"]
)

use_live_api = st.sidebar.checkbox("Use live API market data", value=False)

market_info = get_market_data(selected_city)

base_rent = market_info["rent"]
growth_rate = market_info["growth"]
default_vacancy = market_info["vacancy"]
risk_modifier = market_info["risk_modifier"]

st.sidebar.write("### Market Snapshot")
st.sidebar.write(f"**City:** {selected_city}")
st.sidebar.write(f"**Base Rent:** ${base_rent:,.0f}")
st.sidebar.write(f"**Growth Rate:** {growth_rate * 100:.2f}%")
st.sidebar.write(f"**Default Vacancy:** {default_vacancy}%")
st.sidebar.write(f"**Risk Modifier:** {risk_modifier:.2f}")
st.sidebar.markdown("---")
st.sidebar.write("⚡ Powered by AssetGuard AI")

# =========================================================
# FORECAST DATA
# =========================================================
df_clean = build_market_history(base_rent, growth_rate)
forecast = forecast_rent(df_clean)

future_rent = float(forecast["yhat"].iloc[-1])
last_actual_rent = float(df_clean["y"].iloc[-1])
rent_growth_pct = ((future_rent - last_actual_rent) / last_actual_rent) * 100

# =========================================================
# PROPERTY INPUTS
# =========================================================
st.markdown("## 📥 Property Inputs")
col1, col2 = st.columns(2)

with col1:
    purchase_price = st.number_input(
        "💰 Purchase Price",
        min_value=10000.0,
        value=250000.0,
        step=5000.0,
    )

with col2:
    rent = st.number_input(
        "🏠 Monthly Rent",
        min_value=100.0,
        value=float(base_rent),
        step=50.0,
    )

st.markdown("## ⚙️ Investment Assumptions")
col3, col4, col5 = st.columns(3)

with col3:
    monthly_mortgage = st.number_input(
        "🏦 Monthly Mortgage",
        min_value=0.0,
        value=900.0,
        step=50.0,
    )

with col4:
    monthly_expenses = st.number_input(
        "🧾 Monthly Expenses",
        min_value=0.0,
        value=250.0,
        step=25.0,
    )

with col5:
    vacancy_rate_percent = st.slider(
        "🏚️ Vacancy Rate (%)",
        min_value=0,
        max_value=30,
        value=int(default_vacancy),
    )

# =========================================================
# MAIN INVESTMENT ANALYSIS
# =========================================================
result = analyze_investment(
    purchase_price=purchase_price,
    rent=rent,
    mortgage=monthly_mortgage,
    expenses=monthly_expenses,
    vacancy_rate=vacancy_rate_percent,
    risk_modifier=risk_modifier,
)

cash_flow = result["cash_flow"]
roi = result["roi"]
cap_rate = result["cap_rate"]
risk_level = result["risk"]
recommendation = result["recommendation"]
score = result["score"]

insight = generate_insight(recommendation)

# =========================================================
# INVESTMENT DECISION
# =========================================================
st.markdown("## 🚀 Investment Decision")
if recommendation == "BUY":
    st.warning(f"⚠️ {recommendation}")
elif recommendation == "HOLD":
    st.info(f"ℹ️ {recommendation}")
else:
    st.error(f"❌ {recommendation}")

# =========================================================
# DASHBOARD
# =========================================================
st.markdown("## 📊 Investment Dashboard")
m1, m2, m3, m4 = st.columns(4)

m1.metric("💸 Monthly Cash Flow", f"${cash_flow:,.2f}")
m2.metric("📈 ROI", f"{roi:.2f}%")
m3.metric("🏢 Cap Rate", f"{cap_rate:.2f}%")
m4.metric("⚠️ Risk Level", risk_level)

st.markdown("### 📊 Deal Score")
st.progress(score / 9)
st.write(f"**{score}/9 Investment Score**")

# =========================================================
# INSIGHT
# =========================================================
st.markdown("## 🤖 AssetGuard Insight")
if recommendation == "BUY":
    st.warning(insight)
elif recommendation == "HOLD":
    st.info(insight)
else:
    st.error(insight)

st.markdown("### 📌 Key Reason")
for reason in generate_key_reasons(roi, cash_flow, cap_rate, recommendation):
    st.write(f"• {reason}")

# =========================================================
# RENT TREND FORECAST
# =========================================================
st.markdown("## 📉 Rent Trend Forecast")
chart_df = forecast[["ds", "yhat"]].copy()
chart_df.columns = ["Year", "Projected Rent"]

fig = px.line(
    chart_df,
    x="Year",
    y="Projected Rent",
    markers=True,
    title=f"Projected Monthly Rent Over Time — {selected_city}",
)
fig.update_layout(
    xaxis_title="Year",
    yaxis_title="Projected Monthly Rent ($)",
    template="plotly_dark",
)

st.plotly_chart(fig, use_container_width=True)
st.caption("Projected rent trend remains upward over the forecast horizon.")

# =========================================================
# SCENARIO SIMULATOR
# =========================================================
st.markdown("## 🔮 Scenario Simulator")

scenario_df = pd.DataFrame(
    build_scenarios(
        purchase_price=purchase_price,
        rent=rent,
        mortgage=monthly_mortgage,
        expenses=monthly_expenses,
        vacancy_rate_percent=vacancy_rate_percent,
    )
)

st.dataframe(scenario_df, use_container_width=True)

# =========================================================
# MULTI-PROPERTY COMPARISON
# =========================================================
st.markdown("## 🏘️ Multi-Property Comparison")

comparison_properties = pd.DataFrame([
    {
        "Property": "Property A",
        "Purchase Price": 250000,
        "Monthly Rent": 1500,
        "Mortgage": 900,
        "Expenses": 250,
        "Vacancy": 5,
    },
    {
        "Property": "Property B",
        "Purchase Price": 300000,
        "Monthly Rent": 1900,
        "Mortgage": 1100,
        "Expenses": 300,
        "Vacancy": 4,
    },
    {
        "Property": "Property C",
        "Purchase Price": 220000,
        "Monthly Rent": 1400,
        "Mortgage": 850,
        "Expenses": 220,
        "Vacancy": 6,
    },
])

comparison_df = pd.DataFrame(
    build_comparison_results(comparison_properties, risk_modifier)
)

st.dataframe(comparison_df, use_container_width=True)

compare_fig = px.bar(
    comparison_df,
    x="Property",
    y="ROI (%)",
    color="Recommendation",
    title="ROI Comparison Across Properties",
    template="plotly_dark",
)
st.plotly_chart(compare_fig, use_container_width=True)

# =========================================================
# SUMMARY
# =========================================================
st.markdown("## 🧾 AssetGuard Summary")
st.write(f"**City:** {selected_city}")
st.write(f"**Purchase Price:** ${purchase_price:,.2f}")
st.write(f"**Monthly Rent:** ${rent:,.2f}")
st.write(f"**Forecasted Future Rent:** ${future_rent:,.2f}")
st.write(f"**Projected Rent Growth:** {rent_growth_pct:.2f}%")
st.write(f"**Monthly Mortgage:** ${monthly_mortgage:,.2f}")
st.write(f"**Monthly Expenses:** ${monthly_expenses:,.2f}")
st.write(f"**Vacancy Rate:** {vacancy_rate_percent}%")
st.write(f"**Recommendation:** {recommendation}")
st.write(f"**Risk Level:** {risk_level}")
st.write(f"**Investment Score:** {score}/9")

# =========================================================
# PDF EXPORT
# =========================================================
st.markdown("## 📄 Export Report")

report_data = {
    "City": selected_city,
    "Purchase Price": purchase_price,
    "Monthly Rent": rent,
    "Forecasted Future Rent": round(future_rent, 2),
    "Projected Rent Growth %": round(rent_growth_pct, 2),
    "Cash Flow": cash_flow,
    "ROI": f"{roi:.2f}%",
    "Cap Rate": f"{cap_rate:.2f}%",
    "Recommendation": recommendation,
    "Risk": risk_level,
    "Investment Score": f"{score}/9",
}

pdf_file = generate_pdf(report_data)

st.download_button(
    label="📥 Download PDF Report",
    data=pdf_file,
    file_name="assetguard_report.pdf",
    mime="application/pdf",
)