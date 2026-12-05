"""Financial Pulse powered by Model Context Protocol."""

import json
import subprocess
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
MCP_PYTHON = ROOT / ".venv-mcp" / "bin" / "python"


def financial_pulse_page(months, month_label):

    st.header("Financial Pulse")

    st.caption(
        "Understand your monthly financial position "
        "through standardized financial intelligence tools."
    )

    if not months:
        st.info("No financial records available.")
        return

    if not MCP_PYTHON.is_file():
        st.warning(
            "Financial Pulse requires the optional "
            "MCP environment. Other features remain available."
        )
        return

    st.subheader("Reporting Period")

    default = (
        months.index("2019-07")
        if "2019-07" in months
        else 0
    )

    month = st.selectbox(
        "Select financial period",
        months,
        index=default,
        format_func=month_label,
        key="financial_pulse_month"
    )

    if st.button(
        "Generate Financial Pulse",
        type="primary",
        key="generate_financial_pulse"
    ):

        st.session_state.pop("financial_pulse_result", None)

        try:

            with st.spinner("Retrieving financial intelligence..."):

                process = subprocess.run(
                    [
                        str(MCP_PYTHON),
                        "-m",
                        "src.integrations.mcp_client",
                        month
                    ],
                    cwd=str(ROOT),
                    capture_output=True,
                    text=True,
                    timeout=60,
                    check=True
                )

                result = json.loads(process.stdout)

                if result.get("status") != "success":
                    raise ValueError("MCP execution unsuccessful.")

                st.session_state["financial_pulse_result"] = result

        except Exception as error:

            st.error(
                "Financial Pulse is temporarily unavailable. "
                "All other FinPilotAI features remain accessible."
            )

            with st.expander("Error details"):
                st.text(str(error))

            return

    result = st.session_state.get("financial_pulse_result")

    if not result or result["data"]["month"] != month:
        st.info("Generate a snapshot for the selected period.")
        return

    data = result["data"]

    income = data["income"]
    expenses = data["expenses"]
    net = data["net_cash_flow"]
    savings = data["savings_rate"]

    st.divider()

    st.subheader("Monthly Financial Overview")

    st.caption(
        "Financial performance for " + month_label(month)
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Income", f"${income:,.2f}")
    c2.metric("Total Expenses", f"${expenses:,.2f}")
    c3.metric("Net Cash Flow", f"${net:,.2f}")

    c4.metric(
        "Savings Rate",
        f"{savings:.2f}%" if savings is not None else "N/A"
    )

    st.divider()

    st.subheader("Financial Health Insights")

    if net > 0:

        st.success(
            "Positive cash flow: your income exceeded "
            "your expenses during this reporting period."
        )

    elif net < 0:

        st.error(
            "Cash flow deficit: your expenses exceeded "
            f"your income by ${abs(net):,.2f}."
        )

    else:

        st.info(
            "Balanced cash flow: your income and "
            "expenses were equal."
        )

    if savings is not None:

        st.write(
            f"Your savings rate for this period was "
            f"**{savings:.2f}%**."
        )

    st.divider()

    advanced_pulse_insights(data)

    st.divider()

    st.subheader("Financial Intelligence Connectivity")

    st.success(
        "Financial information successfully retrieved "
        "through Model Context Protocol."
    )

    with st.expander("View technical execution details"):

        st.write("**Protocol:**", result["protocol"])
        st.write("**Protocol Version:**", result["protocol_version"])
        st.write("**Transport:**", result["transport"])
        st.write("**Server:**", result["server"])
        st.write("**Discovered Tools:**", ", ".join(
            result["discovered_tools"]
        ))
        st.write("**Executed Tool:**", result["executed_tool"])
        st.write("**Financial Agent:**", data["agent"])
        st.write("**Data Source:**", data["source"])
        st.write("**Processing:** Local CPU")

        st.json(result)

    st.caption(
        "Powered by Model Context Protocol | "
        "Local execution | Historical financial data"
    )



def advanced_pulse_insights(data):

    insights = data.get("resilience_insights")

    if not insights:
        st.info("Generate a new Financial Pulse to view advanced insights.")
        return

    income = data["income"]
    expenses = data["expenses"]
    net = data["net_cash_flow"]

    def money(value):
        return (
            f"-${abs(value):,.2f}"
            if value < 0 else f"${value:,.2f}"
        )

    def percentage(value):
        return f"{value:.2f}%" if value is not None else "N/A"

    st.subheader("Spending Intelligence")

    st.caption(
        "Understand spending efficiency, financial capacity "
        "and changes in your monthly financial behavior."
    )

    c1, c2 = st.columns(2)

    c1.metric(
        "Daily Spending Rate",
        money(insights["daily_spending_rate"])
    )

    c2.metric(
        "Financial Breathing Room",
        money(insights["financial_breathing_room"])
    )

    c3, c4 = st.columns(2)

    c3.metric(
        "Expense-to-Income Ratio",
        percentage(insights["expense_to_income_ratio"])
    )

    c4.metric(
        "Monthly Spending Change",
        percentage(insights["monthly_spending_change"])
    )

    st.caption(
        "Breathing room measures remaining monthly income "
        "before expenses exceed income."
    )

    st.divider()

    st.subheader("Monthly Spending Comparison")

    previous = insights["previous_month_expenses"]

    if previous is not None:

        import pandas as pd

        comparison = pd.DataFrame({
            "Period": [
                insights["previous_month"],
                data["month"]
            ],
            "Expenses": [previous, expenses]
        }).set_index("Period")

        st.bar_chart(comparison, color="#31594D")

        difference = expenses - previous

        if difference < 0:
            st.success(
                f"Spending decreased by "
                f"{money(abs(difference))} "
                "compared with the previous month."
            )
        elif difference > 0:
            st.warning(
                f"Spending increased by "
                f"{money(difference)} "
                "compared with the previous month."
            )
        else:
            st.info("Monthly spending remained unchanged.")

    else:
        st.info("Previous-month records are unavailable.")

    st.divider()

    st.subheader("Emergency Fund Estimator")

    st.caption(
        "Illustrative financial reserve targets "
        "based on the selected month's expenses."
    )

    e1, e2 = st.columns(2)

    e1.metric(
        "3-Month Expense Reserve",
        money(insights["emergency_fund_3_months"])
    )

    e2.metric(
        "6-Month Expense Reserve",
        money(insights["emergency_fund_6_months"])
    )

    st.info(
        "These are estimated reserve targets, not actual "
        "savings balances. Unusual monthly expenses may "
        "make these estimates less representative."
    )

    st.divider()

    st.subheader("Savings Opportunity Simulator")

    st.caption(
        "Explore how reducing expenses could improve "
        "your financial position."
    )

    reduction = st.slider(
        "Hypothetical expense reduction (%)",
        min_value=0,
        max_value=50,
        value=10,
        step=5,
        key="pulse_savings_simulator"
    )

    monthly_savings = expenses * reduction / 100
    projected_net = net + monthly_savings

    projected_rate = (
        projected_net / income * 100
        if income > 0 else None
    )

    s1, s2 = st.columns(2)

    s1.metric(
        "Potential Monthly Savings",
        money(monthly_savings)
    )

    s2.metric(
        "Annualized Savings Opportunity",
        money(monthly_savings * 12)
    )

    s3, s4 = st.columns(2)

    s3.metric(
        "Projected Monthly Cash Flow",
        money(projected_net)
    )

    s4.metric(
        "Projected Savings Rate",
        percentage(projected_rate)
    )

    st.caption(
        "Hypothetical scenario assuming unchanged income "
        "and consistent expense reductions. "
        "Not a financial forecast."
    )

    st.divider()

    st.subheader("Personalized Financial Insights")

    if net < 0:
        st.warning(
            "Cash Flow Pressure: Review unusually large "
            "expenses and identify adjustable spending."
        )

        if expenses > 0:
            required_reduction = -net / expenses * 100

            st.write(
                f"With income unchanged, expenses would "
                f"need to decrease by approximately "
                f"**{required_reduction:.2f}%** "
                "to reach break-even."
            )

    elif net > 0:
        st.success(
            "Financial Surplus: Consider allocating part "
            "of your surplus toward emergency savings "
            "or future financial goals."
        )

        st.write(
            f"Your available monthly surplus is "
            f"**{money(net)}**."
        )

    else:
        st.info(
            "Balanced Cash Flow: Income and expenses "
            "are equal, leaving no additional surplus."
        )

    change = insights["monthly_spending_change"]

    if change is not None and change > 0:
        st.write(
            "Spending Trend: Review the categories "
            "responsible for the increase in expenses."
        )

    elif change is not None and change < 0:
        st.write(
            "Spending Trend: Expenses are lower than "
            "the previous month. Assess whether this "
            "improvement is sustainable."
        )

    st.caption(
        "Insights are generated using deterministic "
        "financial calculations from historical data."
    )
