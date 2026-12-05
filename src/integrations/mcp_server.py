"""Local MCP server for FinPilotAI Financial Pulse."""

import sys
import re
from pathlib import Path
from decimal import Decimal
from datetime import datetime, timedelta
from calendar import monthrange
from contextlib import redirect_stdout

from mcp.server.fastmcp import FastMCP

ROOT = Path(__file__).resolve().parents[2]

sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src" / "pipelines"))
sys.path.insert(0, str(ROOT / "src" / "orchestration"))

with redirect_stdout(sys.stderr):
    from orchestrator import execute_route, make_route

mcp = FastMCP("FinPilotAI Financial Pulse")


@mcp.tool()
def monthly_expense_summary(month: str) -> dict:
    """Retrieve historical monthly financial health for YYYY-MM."""

    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", month):
        raise ValueError("Month must use YYYY-MM format.")

    with redirect_stdout(sys.stderr):
        result = execute_route(
            make_route(
                "expense",
                "monthly_summary",
                month=month
            )
        )

    if not result.get("data"):
        raise ValueError("No financial records found.")

    row = result["data"][0]

    income = Decimal(str(row["income"]))
    expenses = Decimal(str(row["expenses"]))
    net = income - expenses

    savings = (
        net / income * 100
        if income != 0
        else None
    )

    # Retrieve the previous calendar month using the existing agent.
    selected_date = datetime.strptime(month, "%Y-%m")

    previous_month = (
        selected_date.replace(day=1) - timedelta(days=1)
    ).strftime("%Y-%m")

    with redirect_stdout(sys.stderr):
        previous_result = execute_route(
            make_route(
                "expense",
                "monthly_summary",
                month=previous_month
            )
        )

    previous_expenses = None

    if previous_result.get("data"):
        previous_row = previous_result["data"][0]
        previous_expenses = Decimal(
            str(previous_row["expenses"])
        )

    spending_change = None

    if previous_expenses is not None and previous_expenses != 0:
        spending_change = (
            (expenses - previous_expenses)
            / previous_expenses * 100
        )

    days = monthrange(
        selected_date.year,
        selected_date.month
    )[1]

    return {
        "resilience_insights": {
            "expense_to_income_ratio": (
                round(float(expenses / income * 100), 2)
                if income > 0 else None
            ),
            "daily_spending_rate": round(
                float(expenses / days), 2
            ),
            "financial_breathing_room": float(max(net, 0)),
            "previous_month": previous_month,
            "previous_month_expenses": (
                float(previous_expenses)
                if previous_expenses is not None else None
            ),
            "monthly_spending_change": (
                round(float(spending_change), 2)
                if spending_change is not None else None
            ),
            "emergency_fund_3_months": round(
                float(expenses * 3), 2
            ),
            "emergency_fund_6_months": round(
                float(expenses * 6), 2
            )
        },
        "month": month,
        "income": float(income),
        "expenses": float(expenses),
        "net_cash_flow": float(net),
        "savings_rate": (
            round(float(savings), 2)
            if savings is not None
            else None
        ),
        "source": "FinPilotAI DuckDB",
        "agent": "Expense Analysis Agent"
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")
