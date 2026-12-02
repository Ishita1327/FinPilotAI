"""
Budget risk tools for FinPilotAI.

Reuses the Budget Planning Agent's calculations.
Does not combine unrelated financial datasets.
"""

from decimal import Decimal, ROUND_HALF_UP

from budget_planning_agent import run_tool as run_budget_tool


def budget_risk(month):
    result = {
        "tool": "budget_risk",
        "month": month,
        "status": "ok",
        "rows": []
    }

    if month is None:
        result["status"] = "needs_month"
        return result

    rows = run_budget_tool(
        "budget_overview",
        month,
        None
    )

    if any(row["status"] == "no_data" for row in rows):
        result["status"] = "no_data"
        return result

    configured = [
        row for row in rows
        if row["budget"] is not None
    ]

    unconfigured = [
        row for row in rows
        if row["budget"] is None
    ]

    if not configured:
        result["status"] = "no_budget"
        return result

    total_budget = sum(
        (Decimal(row["budget"]) for row in configured),
        Decimal("0.00")
    )

    total_spent = sum(
        (Decimal(row["spent"]) for row in configured),
        Decimal("0.00")
    )

    over_budget = [
        row for row in configured
        if row["over_budget"] is True
    ]

    utilization = None

    if total_budget > 0:
        utilization = (
            total_spent / total_budget * 100
        ).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )

    result["rows"] = configured

    result["summary"] = {
        "configured_categories": len(configured),
        "unconfigured_categories": len(unconfigured),
        "over_budget_categories": len(over_budget),
        "total_budget": total_budget,
        "total_spent": total_spent,
        "total_remaining": total_budget - total_spent,
        "utilization_percent": utilization
    }

    return result


def render_budget_risk(result):
    status = result["status"]

    if status == "needs_month":
        return (
            "Please specify a month and year "
            "for budget risk analysis."
        )

    if status == "no_data":
        return (
            "No transaction data found for "
            + str(result["month"])
            + ". Budget risk cannot be assessed."
        )

    if status == "no_budget":
        return (
            "No category budget limits are configured. "
            "Budget risk cannot be assessed."
        )

    summary = result["summary"]

    lines = [
        "BUDGET RISK ANALYSIS",
        "-" * 50,
        f"Month: {result['month']}",
        (
            "Configured categories: "
            + str(summary["configured_categories"])
        ),
        (
            "Categories over budget: "
            + str(summary["over_budget_categories"])
        )
    ]

    for row in result["rows"]:
        remaining = Decimal(row["remaining"])

        lines.extend([
            "",
            f"Category: {row['category']}",
            f"Budget: ${Decimal(row['budget']):,.2f}",
            f"Spent: ${Decimal(row['spent']):,.2f}"
        ])

        if remaining < 0:
            lines.append(
                f"OVER BUDGET by ${abs(remaining):,.2f}"
            )
        elif remaining == 0:
            lines.append("Budget exactly met.")
        else:
            lines.append(
                f"Remaining: ${remaining:,.2f}"
            )

    lines.extend([
        "",
        "CONFIGURED BUDGET TOTALS",
        "-" * 50,
        f"Total budget: ${summary['total_budget']:,.2f}",
        f"Total spent: ${summary['total_spent']:,.2f}"
    ])

    remaining = summary["total_remaining"]

    if remaining < 0:
        lines.append(
            f"Combined overspending: ${abs(remaining):,.2f}"
        )
    else:
        lines.append(
            f"Combined remaining: ${remaining:,.2f}"
        )

    utilization = summary["utilization_percent"]

    lines.append(
        "Budget utilization: "
        + (
            f"{utilization:.2f}%"
            if utilization is not None
            else "N/A"
        )
    )

    lines.append(
        "Unbudgeted spending categories: "
        + str(summary["unconfigured_categories"])
    )

    lines.extend([
        "",
        "BUDGET INSIGHTS",
        "-" * 50
    ])

    if summary["over_budget_categories"] > 0:
        lines.append(
            "At least one configured category exceeded "
            "its budget. Review these categories even "
            "if the combined budget has money remaining."
        )
    else:
        lines.append(
            "No configured category exceeded its budget."
        )

    lines.extend([
        "Only configured categories are included in totals.",
        "Current configured limits are applied to the "
        "requested historical month.",
        "These indicators are not future risk predictions."
    ])

    return "\n".join(lines)
