"""Interactive historical expense dashboard."""

from decimal import Decimal

import pandas as pd
import streamlit as st

from duckdb_connection import get_duckdb_connection
from orchestrator import execute_route, make_route


def money(value):
    amount = Decimal(str(value))

    if amount < 0:
        return f"-${abs(amount):,.2f}"

    return f"${amount:,.2f}"


def load_expenses():

    conn = get_duckdb_connection()

    try:
        rows = conn.execute("""
            SELECT
                transaction_date,
                year_month,
                description,
                category,
                account_name,
                ABS(signed_amount) AS expense
            FROM RAW.PERSONAL_TRANSACTIONS
            WHERE signed_amount < 0
              AND is_transfer_candidate = FALSE
            ORDER BY transaction_date DESC
        """).fetchall()

    finally:
        conn.close()

    frame = pd.DataFrame(
        rows,
        columns=[
            "Date",
            "Month",
            "Merchant",
            "Category",
            "Account",
            "Amount"
        ]
    )

    frame["Merchant"] = frame["Merchant"].fillna(
        "Unknown merchant"
    )

    frame["Category"] = frame["Category"].fillna(
        "Uncategorized"
    )

    return frame


def expenses_page(months, month_label):

    st.title("Expense Analysis")

    st.caption(
        "Explore historical spending patterns, "
        "categories and individual transactions."
    )

    expenses = load_expenses()

    if expenses.empty or not months:
        st.info("No expense records available.")
        return

    left, middle, right = st.columns(3)

    with left:
        month = st.selectbox(
            "Financial period",
            months,
            index=(
                months.index("2019-07")
                if "2019-07" in months else 0
            ),
            format_func=month_label,
            key="expense_month"
        )

    monthly = expenses[
        expenses["Month"] == month
    ].copy()

    categories = sorted(
        monthly["Category"].unique().tolist()
    )

    with middle:
        category = st.selectbox(
            "Spending category",
            ["All categories"] + categories,
            key="expense_category"
        )

    filtered = monthly.copy()

    if category != "All categories":
        filtered = filtered[
            filtered["Category"] == category
        ]

    merchants = sorted(
        filtered["Merchant"].unique().tolist()
    )

    with right:
        merchant = st.selectbox(
            "Merchant",
            ["All merchants"] + merchants,
            key="expense_merchant"
        )

    if merchant != "All merchants":
        filtered = filtered[
            filtered["Merchant"] == merchant
        ]

    total = sum(
        filtered["Amount"],
        Decimal("0")
    )

    count = len(filtered)

    average = (
        total / count
        if count else Decimal("0")
    )

    largest = (
        max(filtered["Amount"])
        if count else Decimal("0")
    )

    st.caption("Metrics reflect the selected filters.")

    a, b, c, d = st.columns(4)

    a.metric("Total Expenses", money(total))
    b.metric("Transactions", count)
    c.metric("Average Expense", money(average))
    d.metric("Largest Expense", money(largest))

    st.divider()

    if filtered.empty:
        st.info("No expenses match the selected filters.")

    else:

        category_totals = (
            filtered.groupby("Category")["Amount"]
            .sum()
            .sort_values(ascending=False)
            .reset_index()
        )

        category_totals["Amount"] = (
            category_totals["Amount"].astype(float)
        )

        chart_col, table_col = st.columns(2)

        with chart_col:

            st.subheader("Spending by Category")

            st.bar_chart(
                category_totals,
                x="Category",
                y="Amount",
                color="#34D399"
            )

        with table_col:

            st.subheader("Category Breakdown")

            st.dataframe(
                category_totals,
                hide_index=True,
                width="stretch",
                column_config={
                    "Amount": st.column_config.NumberColumn(
                        "Total Spending",
                        format="$%.2f"
                    )
                }
            )

        st.subheader("Largest Expenses")

        largest_rows = (
            filtered.sort_values(
                "Amount",
                ascending=False
            )
            .head(10)
            .copy()
        )

        largest_rows["Amount"] = (
            largest_rows["Amount"].astype(float)
        )

        st.dataframe(
            largest_rows[
                ["Date", "Merchant", "Category", "Amount"]
            ],
            hide_index=True,
            width="stretch",
            column_config={
                "Amount": st.column_config.NumberColumn(
                    "Expense",
                    format="$%.2f"
                )
            }
        )

    st.divider()

    st.subheader("Historical Spending Trend")

    st.caption(
        "All recorded months, using the selected "
        "category and merchant filters."
    )

    history = expenses.copy()

    if category != "All categories":
        history = history[
            history["Category"] == category
        ]

    if merchant != "All merchants":
        history = history[
            history["Merchant"] == merchant
        ]

    trend = (
        history.groupby("Month")["Amount"]
        .sum()
        .reindex(sorted(months), fill_value=0)
        .reset_index()
    )

    trend["Amount"] = trend["Amount"].astype(float)

    st.line_chart(
        trend,
        x="Month",
        y="Amount",
        color="#34D399"
    )

    st.divider()

    st.subheader("Expense Analysis Agent")

    st.caption(
        "Agent insights for the entire selected month, "
        "independent of category and merchant filters."
    )

    result = execute_route(
        make_route(
            "expense",
            "monthly_summary",
            month=month
        )
    )

    st.caption(
        "Agent: " + result["agent_name"]
    )

    st.caption(
        "Tool: " + result["tool"]
    )

    with st.container(border=True):
        st.text(result["answer"])

    with st.expander("Unusually high spending months"):

        anomalies = execute_route(
            make_route(
                "expense",
                "high_spending_months"
            )
        )

        st.text(anomalies["answer"])

    st.subheader("Transaction History")

    transactions = filtered.copy()

    transactions["Amount"] = (
        transactions["Amount"].astype(float)
    )

    st.dataframe(
        transactions[
            ["Date", "Merchant", "Category",
             "Account", "Amount"]
        ],
        hide_index=True,
        width="stretch",
        column_config={
            "Amount": st.column_config.NumberColumn(
                "Expense",
                format="$%.2f"
            )
        }
    )

    st.caption(
        "Historical demonstration data. "
        "Potential transfers are excluded. "
        "Amounts are displayed in USD."
    )
