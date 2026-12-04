"""Interactive budget planning dashboard."""

from decimal import Decimal

import pandas as pd
import streamlit as st

from orchestrator import execute_route, make_route


def money(value):
    if value is None:
        return "Not configured"

    amount = Decimal(str(value))

    if amount < 0:
        return f"-${abs(amount):,.2f}"

    return f"${amount:,.2f}"


def budget_page(months, month_label):

    st.title("Budget Planning")

    st.caption(
        "Compare historical spending with "
        "configured budget limits."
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
        key="budget_month"
    )

    result = execute_route(
        make_route(
            "budget",
            "budget_overview",
            month=month
        )
    )

    rows = [
        row for row in (result["data"] or [])
        if "category" in row and "spent" in row
    ]

    if not rows:
        st.info(result["answer"])
        return

    configured = [
        row for row in rows
        if row.get("budget") is not None
    ]

    unconfigured = [
        row for row in rows
        if row.get("budget") is None
    ]

    total_budget = sum(
        (Decimal(str(row["budget"]))
         for row in configured),
        Decimal("0")
    )

    total_spent = sum(
        (Decimal(str(row["spent"]))
         for row in configured),
        Decimal("0")
    )

    remaining = total_budget - total_spent

    utilization = (
        total_spent / total_budget * 100
        if total_budget > 0 else None
    )

    a, b, c, d = st.columns(4)

    a.metric("Total Budget", money(total_budget))
    b.metric("Budgeted Spending", money(total_spent))
    c.metric("Remaining Budget", money(remaining))
    d.metric(
        "Budget Utilization",
        f"{utilization:.2f}%"
        if utilization is not None else "N/A"
    )

    st.caption(
        "These metrics include configured budget "
        "categories only, not all monthly expenses."
    )

    over_budget = [
        row for row in configured
        if Decimal(str(row["spent"])) >
           Decimal(str(row["budget"]))
    ]

    if not configured:
        st.info("No budget limits are configured.")

    elif over_budget:
        st.warning(
            f"{len(over_budget)} configured "
            "category/categories exceeded their budget."
        )

    else:
        st.success(
            "All configured categories are within budget."
        )

    st.divider()

    st.subheader("Budget vs Actual Spending")

    if configured:

        chart = pd.DataFrame([
            {
                "Category": row["category"],
                "Budget": float(row["budget"]),
                "Actual Spending": float(row["spent"])
            }
            for row in configured
        ])

        st.bar_chart(
            chart,
            x="Category",
            y=["Budget", "Actual Spending"],
            stack=False,
            color=["#31594D", "#C39861"]
        )

    st.subheader("Category Budget Performance")

    for row in configured:

        budget = Decimal(str(row["budget"]))
        spent = Decimal(str(row["spent"]))
        balance = budget - spent

        st.markdown("**" + row["category"] + "**")

        st.write(
            f"{money(spent)} spent / "
            f"{money(budget)} budget"
        )

        if budget > 0:
            progress = min(
                max(float(spent / budget), 0.0),
                1.0
            )

            st.progress(progress)

        if balance < 0:
            st.warning(
                "Over budget by " + money(abs(balance))
            )
        else:
            st.caption(
                money(balance) + " remaining"
            )

    st.divider()

    st.subheader("Complete Budget Breakdown")

    table = pd.DataFrame([
        {
            "Category": row["category"],
            "Actual Spending": money(row["spent"]),
            "Budget": money(row.get("budget")),
            "Remaining": money(row.get("remaining")),
            "Status": (
                "Not configured"
                if row.get("budget") is None
                else "Over budget"
                if row.get("over_budget")
                else "Within budget"
            )
        }
        for row in rows
    ])

    st.dataframe(
        table,
        hide_index=True,
        width="stretch"
    )

    if unconfigured:
        st.info(
            f"{len(unconfigured)} spending categories "
            "have no configured budget. "
            "They are excluded from budget utilization."
        )

    st.divider()

    st.subheader("Budget Planning Agent")

    st.caption(
        "Generate a suggested budget using "
        "historical category spending."
    )

    categories = sorted({
        row["category"] for row in rows
    })

    category = st.selectbox(
        "Category for budget suggestion",
        categories,
        index=(
            categories.index("Groceries")
            if "Groceries" in categories else 0
        ),
        key="budget_suggestion_category"
    )

    suggestion = execute_route(
        make_route(
            "budget",
            "suggest_budget",
            month=month,
            category=category
        )
    )

    st.caption(
        "Agent: " + suggestion["agent_name"]
    )

    st.caption(
        "Tool: " + suggestion["tool"]
    )

    with st.container(border=True):
        st.text(suggestion["answer"])

    st.caption(
        "Suggestions use historical spending and "
        "do not automatically change configured budgets."
    )

    with st.expander("Complete agent analysis"):
        st.text(result["answer"])

    st.caption(
        "Historical demonstration data. "
        "All calculations run locally."
    )
