def analyze_investment(
    purchase_price,
    rent,
    mortgage,
    expenses,
    vacancy_rate,
    risk_modifier=1.0
):
    effective_rent = rent * (1 - vacancy_rate / 100)
    cash_flow = effective_rent - mortgage - expenses

    annual_cash_flow = cash_flow * 12
    roi = (annual_cash_flow / purchase_price) * 100
    cap_rate = (effective_rent * 12 / purchase_price) * 100

    adjusted_roi = roi / risk_modifier if risk_modifier else roi

    if adjusted_roi > 5:
        recommendation = "BUY"
    elif adjusted_roi > 3:
        recommendation = "HOLD"
    else:
        recommendation = "AVOID"

    if adjusted_roi > 6:
        risk = "Low"
    elif adjusted_roi > 3:
        risk = "Medium"
    else:
        risk = "High"

    score = 0
    if roi > 5:
        score += 3
    elif roi > 3:
        score += 2
    elif roi > 1:
        score += 1

    if cash_flow > 300:
        score += 3
    elif cash_flow > 150:
        score += 2
    elif cash_flow > 0:
        score += 1

    if cap_rate > 7:
        score += 3
    elif cap_rate > 5:
        score += 2
    elif cap_rate > 3:
        score += 1

    return {
        "effective_rent": round(effective_rent, 2),
        "cash_flow": round(cash_flow, 2),
        "roi": round(roi, 2),
        "cap_rate": round(cap_rate, 2),
        "risk": risk,
        "recommendation": recommendation,
        "score": score,
    }


def generate_insight(recommendation):
    if recommendation == "BUY":
        return "This property appears investable, though returns should still be monitored against market changes."
    elif recommendation == "HOLD":
        return "This property is cash-flow positive, but the return profile is modest under the current assumptions."
    else:
        return "This property shows weak returns under the current assumptions. It may carry meaningful downside risk."


def generate_key_reasons(roi, cash_flow, cap_rate, recommendation):
    reasons = []

    if roi < 3:
        reasons.append("ROI is below an acceptable investment threshold.")
    if cash_flow < 200:
        reasons.append("Monthly cash flow is relatively weak.")
    if cap_rate < 5:
        reasons.append("Cap rate is below a strong investment range.")
    if recommendation == "BUY":
        reasons.append("This property shows a decent balance of return and cash flow.")

    return reasons


def build_scenarios(
    purchase_price,
    rent,
    mortgage,
    expenses,
    vacancy_rate_percent
):
    effective_rent_normal = rent * (1 - vacancy_rate_percent / 100)
    cash_flow_normal = effective_rent_normal - mortgage - expenses
    roi_normal = (cash_flow_normal * 12 / purchase_price) * 100

    rent_drop = rent * 0.95
    effective_rent_drop = rent_drop * (1 - vacancy_rate_percent / 100)
    cash_flow_drop = effective_rent_drop - mortgage - expenses
    roi_drop = (cash_flow_drop * 12 / purchase_price) * 100

    high_vacancy = 10
    effective_rent_high_vacancy = rent * (1 - high_vacancy / 100)
    cash_flow_high_vacancy = effective_rent_high_vacancy - mortgage - expenses
    roi_high_vacancy = (cash_flow_high_vacancy * 12 / purchase_price) * 100

    return [
        {
            "Scenario": "Normal",
            "Effective Monthly Rent": round(effective_rent_normal, 2),
            "Monthly Cash Flow": round(cash_flow_normal, 2),
            "ROI (%)": round(roi_normal, 2),
        },
        {
            "Scenario": "Rent Drop (-5%)",
            "Effective Monthly Rent": round(effective_rent_drop, 2),
            "Monthly Cash Flow": round(cash_flow_drop, 2),
            "ROI (%)": round(roi_drop, 2),
        },
        {
            "Scenario": "High Vacancy (10%)",
            "Effective Monthly Rent": round(effective_rent_high_vacancy, 2),
            "Monthly Cash Flow": round(cash_flow_high_vacancy, 2),
            "ROI (%)": round(roi_high_vacancy, 2),
        },
    ]


def build_comparison_results(comparison_properties, risk_modifier):
    results = []

    for _, row in comparison_properties.iterrows():
        comp = analyze_investment(
            purchase_price=row["Purchase Price"],
            rent=row["Monthly Rent"],
            mortgage=row["Mortgage"],
            expenses=row["Expenses"],
            vacancy_rate=row["Vacancy"],
            risk_modifier=risk_modifier,
        )

        results.append({
            "Property": row["Property"],
            "ROI (%)": comp["roi"],
            "Cap Rate (%)": comp["cap_rate"],
            "Monthly Cash Flow": comp["cash_flow"],
            "Recommendation": comp["recommendation"],
            "Risk Level": comp["risk"],
            "Score": comp["score"],
        })

    return results