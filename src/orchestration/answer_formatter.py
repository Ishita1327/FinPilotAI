"""
Deterministic financial answer formatting.
No AI requests or financial recalculation.
"""

from decimal import Decimal

TITLES = {
    "monthly_summary": "Monthly Financial Summary",
    "category_spending": "Category Spending",
    "largest_expenses": "Largest Expenses",
    "high_spending_months": "High Spending Months",
    "budget_status": "Budget Status",
    "budget_overview": "Budget Overview",
    "suggest_budget": "Historical Budget Suggestion",
    "subscription_candidates": "Potential Subscriptions",
    "subscription_spending": "Subscription Spending",
    "merchant_history": "Subscription Payment History"
}

MONEY_FIELDS = {
    "income", "expenses", "net_cash_flow",
    "amount", "signed_amount", "spent", "budget",
    "remaining", "total_spent", "total_paid",
    "average_charge", "total_amount", "total_expenses",
    "historical_average", "optional_10pct_buffer",
    "avg_monthly_expenses", "average_expenses",
    "monthly_expenses", "charge"
}

LABELS = {
    "net_cash_flow": "Net cash flow",
    "historical_average": "Historical average",
    "optional_10pct_buffer": "Suggested limit with 10% buffer",
    "payment_count": "Number of payments",
    "observed_months": "Months with observed payments",
    "recurrence_evidence": "Recurrence evidence"
}


def money(value):

    if value is None:
        return "Not available"

    amount = Decimal(str(value))

    if amount < 0:
        return f"-${abs(amount):,.2f}"

    return f"${amount:,.2f}"


def label(key):

    return LABELS.get(
        key,
        key.replace("_", " ").capitalize()
    )


def format_value(key, value):

    if value is None:
        return "Not available"

    if isinstance(value, bool):
        return "Yes" if value else "No"

    if key in MONEY_FIELDS:
        return money(value)

    if key == "recurrence_evidence":
        return str(value).replace("_", " ").capitalize()

    return str(value)


def format_record(row, agent, indent=""):

    lines = []

    for key, value in row.items():

        if key == "status" and value == "ok":
            continue

        if agent == "budget" and key == "remaining":

            if value is None:
                lines.append(
                    indent + "Remaining budget: Not available"
                )
            else:
                remaining = Decimal(str(value))

                if remaining < 0:
                    lines.append(
                        indent + "Over budget by: "
                        + money(abs(remaining))
                    )
                else:
                    lines.append(
                        indent + "Remaining budget: "
                        + money(remaining)
                    )

            continue

        if isinstance(value, list):

            lines.append(indent + label(key) + ":")

            for item in value:

                if isinstance(item, dict):
                    lines.extend(
                        format_record(
                            item, agent, indent + "  "
                        )
                    )
                    lines.append("")
                else:
                    lines.append(indent + "  " + str(item))

            continue

        if isinstance(value, dict):

            lines.append(indent + label(key) + ":")

            lines.extend(
                format_record(
                    value, agent, indent + "  "
                )
            )

            continue

        lines.append(
            indent + label(key) + ": "
            + format_value(key, value)
        )

    return lines


def format_rows(data, agent, tool):

    title = TITLES.get(tool, label(tool))

    lines = [title.upper(), "-" * 50]

    if not data:

        lines.append(
            "No matching financial records were found."
        )

        return "\n".join(lines)

    rows = data if isinstance(data, list) else [data]

    for number, row in enumerate(rows, 1):

        if len(rows) > 1:
            lines.append(f"Result {number}")

        if isinstance(row, dict):
            lines.extend(format_record(row, agent))
        else:
            lines.append(str(row))

        lines.append("")

    if agent == "expense":

        lines.append(
            "Results use historical transaction records."
        )

    elif agent == "budget":

        lines.append(
            "Configured limits are applied to historical data. "
            "Unconfigured categories do not have a zero budget."
        )

    elif agent == "subscription":

        lines.append(
            "These are historical subscription candidates, "
            "not confirmation of currently active subscriptions."
        )

    return "\n".join(lines)
