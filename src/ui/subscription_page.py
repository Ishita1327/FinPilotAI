"""Interactive subscription analysis dashboard."""

from decimal import Decimal

import pandas as pd
import streamlit as st

from orchestrator import execute_route, make_route


def money(value):
    if value is None:
        return "N/A"
    return f"${Decimal(str(value)):,.2f}"


def subscription_tool(tool, **params):
    result = execute_route(
        make_route("subscription", tool, **params)
    )

    if result.get("status") in {"error", "unsupported"}:
        raise RuntimeError(result["answer"])

    return result


def subscriptions_page(months, month_label):

    st.title("Subscription Analysis")

    st.caption(
        "Explore recurring payments and "
        "historical subscription expenses."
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
        key="subscription_month"
    )

    monthly = subscription_tool(
        "subscription_spending",
        month=month
    )

    rows = monthly["data"] or []
    row = rows[0] if rows else {}

    total = row.get("total_spent")
    payments = row.get(
        "payment_count",
        row.get("payments", row.get("transaction_count"))
    )
    merchants = row.get("merchant_count")

    a, b, c = st.columns(3)

    a.metric("Monthly Spending", money(total))
    b.metric(
        "Recurring Payments",
        payments if payments is not None else "N/A"
    )
    c.metric(
        "Unique Merchants",
        merchants if merchants is not None else "N/A"
    )

    if not rows:
        st.info(
            "No matching subscription spending records."
        )

    st.caption(
        "Historical subscription candidates, "
        "not confirmed active subscriptions."
    )

    st.divider()

    st.subheader("Historical Subscription Spending")

    history = subscription_tool(
        "subscription_spending"
    )

    historical_rows = history["data"] or []

    if historical_rows:

        chart = pd.DataFrame(historical_rows)

        if {"month", "total_spent"}.issubset(chart.columns):

            chart["total_spent"] = (
                chart["total_spent"].astype(float)
            )

            chart = chart.sort_values("month")

            st.line_chart(
                chart,
                x="month",
                y="total_spent",
                color="#31594D"
            )

            st.caption(
                "Recorded subscription spending by month."
            )

        else:
            st.text(history["answer"])

    else:
        st.info("No historical subscription records.")

    st.divider()

    st.subheader("Potential Subscription Candidates")

    candidates = subscription_tool(
        "subscription_candidates"
    )

    candidate_rows = candidates["data"] or []

    if not candidate_rows:
        st.info("No subscription candidates found.")
        return

    table = pd.DataFrame(candidate_rows)

    table = table.rename(columns={
        "merchant": "Merchant",
        "category": "Category",
        "payment_count": "Payments",
        "observed_months": "Observed Months",
        "average_charge": "Average Charge",
        "total_paid": "Total Paid",
        "first_payment": "First Payment",
        "last_payment": "Last Payment",
        "recurrence_evidence": "Recurrence Evidence"
    })

    st.caption(
        "Recurring payment candidates across "
        "the complete historical dataset."
    )

    st.dataframe(
        table,
        hide_index=True,
        width="stretch"
    )

    merchant_totals = {}

    for item in candidate_rows:

        name = item["merchant"]

        merchant_totals[name] = (
            merchant_totals.get(name, Decimal("0"))
            + Decimal(str(item["total_paid"]))
        )

    total_history = sum(
        merchant_totals.values(),
        Decimal("0")
    )

    st.metric(
        "Total Historical Subscription Spending",
        money(total_history)
    )

    st.divider()

    st.subheader("Historical Spending by Merchant")

    merchant_chart = pd.DataFrame([
        {
            "Merchant": name,
            "Total Spending": float(amount)
        }
        for name, amount in merchant_totals.items()
    ])

    st.bar_chart(
        merchant_chart,
        x="Merchant",
        y="Total Spending",
        color="#31594D"
    )

    st.divider()

    st.subheader("Merchant Payment History")

    merchant = st.selectbox(
        "Select merchant",
        sorted(merchant_totals),
        key="subscription_merchant"
    )

    merchant_history = subscription_tool(
        "merchant_history",
        merchant=merchant
    )

    st.metric(
        "Historical Merchant Spending",
        money(merchant_totals[merchant])
    )

    if merchant_history["data"]:

        st.dataframe(
            merchant_history["data"],
            hide_index=True,
            width="stretch"
        )

    else:
        st.info("No matching merchant payment records.")

    with st.expander("Merchant analysis"):
        st.text(merchant_history["answer"])

    st.divider()

    st.subheader("Subscription Analysis Agent")

    st.caption(
        "Agent: " + monthly["agent_name"]
    )

    st.caption(
        "Tool: " + monthly["tool"]
    )

    with st.container(border=True):
        st.text(monthly["answer"])

    with st.expander("Complete subscription analysis"):
        st.text(candidates["answer"])

    st.info(
        "Historical recurring payments do not prove "
        "that subscriptions are currently active."
    )

    st.caption(
        "Historical demonstration data. "
        "All calculations run locally."
    )
