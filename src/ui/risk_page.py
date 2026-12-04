"""Historical financial health and risk dashboard."""

from decimal import Decimal

import pandas as pd
import streamlit as st

from orchestrator import execute_route, make_route


def money(value):
    if value is None:
        return "N/A"

    amount = Decimal(str(value))

    if amount < 0:
        return f"-${abs(amount):,.2f}"

    return f"${amount:,.2f}"


def percent(value):
    if value is None:
        return "N/A"

    return f"{Decimal(str(value)):.2f}%"


def risk_tool(tool, **params):

    result = execute_route(
        make_route("risk", tool, **params)
    )

    if result.get("status") in {"error", "unsupported"}:
        raise RuntimeError(result["answer"])

    return result


def extract_rows(result):

    data = result.get("data")

    if isinstance(data, dict):
        return data.get("rows") or []

    if isinstance(data, list):
        return data

    return []


def risk_page(months, month_label):

    st.title("Financial Insights and Risk")

    st.caption(
        "Monitor historical financial health, "
        "cash flow and spending risk indicators."
    )

    if not months:
        st.info("No financial periods available.")
        return

    month = st.selectbox(
        "Financial period",
        months,
        index=(
            months.index("2019-07")
            if "2019-07" in months else 0
        ),
        format_func=month_label,
        key="risk_month"
    )

    result = risk_tool(
        "monthly_health",
        month=month
    )

    rows = extract_rows(result)

    if not rows:
        st.info(result["answer"])
        return

    row = rows[0]

    income = row.get("income")
    expenses = row.get("expenses")
    net = row.get("net_cash_flow")
    savings = row.get("savings_rate")
    ratio = row.get("expense_to_income_ratio")

    a, b, c, d = st.columns(4)

    a.metric("Monthly Income", money(income))
    b.metric("Monthly Expenses", money(expenses))
    c.metric("Net Cash Flow", money(net))
    d.metric("Savings Rate", percent(savings))

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("Financial Health Indicators")

        status = row.get(
            "cash_flow_status", "Unavailable"
        )

        if net is None:
            st.info("Cash flow status unavailable.")

        elif Decimal(str(net)) < 0:
            st.error("Cash flow deficit detected.")

        elif Decimal(str(net)) > 0:
            st.success("Positive monthly cash flow.")

        else:
            st.info("Balanced monthly cash flow.")

        st.write("Cash flow status:", status)

        st.metric(
            "Expense-to-Income Ratio",
            percent(ratio)
        )

        if row.get("high_spending"):
            st.warning(
                "Unusually high historical spending "
                "detected."
            )
        else:
            st.caption(
                "No high-spending flag for this period."
            )

        if row.get("largest_expense") is not None:

            st.metric(
                "Largest Expense",
                money(row["largest_expense"])
            )

            st.caption(
                str(
                    row.get("largest_expense_merchant")
                    or "Merchant unavailable"
                )
            )

    with right:

        st.subheader("Income vs Expenses")

        if income is not None and expenses is not None:

            chart = pd.DataFrame({
                "Type": ["Income", "Expenses"],
                "Amount": [
                    float(income),
                    float(expenses)
                ]
            })

            st.bar_chart(
                chart,
                x="Type",
                y="Amount",
                color="#34D399"
            )

    st.divider()

    st.subheader("Historical Cash Flow Trend")

    history = risk_tool("monthly_health")

    historical_rows = extract_rows(history)

    if historical_rows:

        chart = pd.DataFrame(historical_rows)

        required = {
            "month",
            "income",
            "expenses",
            "net_cash_flow"
        }

        if required.issubset(chart.columns):

            for column in [
                "income",
                "expenses",
                "net_cash_flow"
            ]:
                chart[column] = (
                    chart[column].astype(float)
                )

            chart = chart.sort_values("month")

            st.line_chart(
                chart,
                x="month",
                y=[
                    "income",
                    "expenses",
                    "net_cash_flow"
                ],
                color=[
                    "#34D399",
                    "#F87171",
                    "#60A5FA"
                ]
            )

    else:
        st.info(
            "Historical trend data unavailable."
        )

    st.divider()

    st.subheader("Historical Risk Analysis")

    deficit_tab, anomaly_tab, budget_tab = st.tabs([
        "Cash Flow Deficits",
        "Spending Anomalies",
        "Budget Risk"
    ])

    with deficit_tab:

        deficits = risk_tool("cash_flow_deficits")

        st.text(deficits["answer"])

    with anomaly_tab:

        anomalies = risk_tool("spending_anomalies")

        st.text(anomalies["answer"])

    with budget_tab:

        budget = risk_tool(
            "budget_risk",
            month=month
        )

        st.text(budget["answer"])

    st.divider()

    st.subheader("Financial Insights and Risk Agent")

    st.caption(
        "Agent: " + result["agent_name"]
    )

    st.caption(
        "Tool: " + result["tool"]
    )

    with st.container(border=True):
        st.text(result["answer"])

    st.info(
        "Risk indicators describe historical records, "
        "not predictions of future financial problems."
    )

    st.caption(
        "Savings rate measures observed net cash flow "
        "relative to income. It is not a verified "
        "savings balance. Potential transfers are excluded."
    )
