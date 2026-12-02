"""FinPilotAI: Gemini-powered expense analysis using DuckDB.

Run from the project root:
    python -u src/agents/expense_analysis_agent.py

Test Gemini without DuckDB:
    python src/agents/expense_analysis_agent.py --test-gemini
"""

import json
import os
import re
import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env", override=True)

sys.path.insert(0, str(ROOT / "src" / "pipelines"))
from duckdb_connection import get_duckdb_connection

TABLE = "RAW.PERSONAL_TRANSACTIONS"
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

TOOLS = (
    "monthly_summary",
    "category_spending",
    "high_spending_months",
    "largest_expenses",
)


def choose_tool(client, question):
    """Use Gemini to select a tool and extract parameters."""

    prompt = (
        "Choose ONE financial analytics tool for the user's question. "
        "Return only JSON with keys tool, month, category. "
        "Allowed tools: monthly_summary, category_spending, "
        "high_spending_months, largest_expenses. "
        "Use monthly_summary for income, expenses, and cash flow. "
        "Use category_spending for spending categories. "
        "Use high_spending_months for spending spikes or unusually high months. "
        "Use largest_expenses for individual large purchases. "
        "Month must be YYYY-MM or null. "
        "Category must be a string or null. "
        "Never invent a month or category.\n"
        "Question: " + question
    )

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0,
        ),
    )

    data = json.loads(response.text)

    tool = data.get("tool")
    if tool not in TOOLS:
        raise ValueError("Gemini selected an unsupported tool")

    month = data.get("month")
    if month is not None:
        month = str(month)
        if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", month):
            raise ValueError("Invalid month from Gemini")

    category = data.get("category")
    if category is not None:
        if not isinstance(category, str) or len(category) > 100:
            raise ValueError("Invalid category from Gemini")

    return tool, month, category


def run_tool(tool, month, category):
    """Execute a read-only, parameterized DuckDB query."""

    filters = [
        "COALESCE(IS_TRANSFER_CANDIDATE, FALSE) = FALSE"
    ]
    params = []

    if month:
        filters.append("YEAR_MONTH = ?")
        params.append(month)

    if tool == "monthly_summary":
        where = " AND ".join(filters)

        sql = f"""
            SELECT
                YEAR_MONTH,
                ROUND(SUM(IF(SIGNED_AMOUNT > 0,
                              SIGNED_AMOUNT, 0)), 2) AS INCOME,
                ROUND(SUM(IF(SIGNED_AMOUNT < 0,
                              -SIGNED_AMOUNT, 0)), 2) AS EXPENSES,
                ROUND(SUM(SIGNED_AMOUNT), 2) AS NET_CASH_FLOW
            FROM {TABLE}
            WHERE {where}
            GROUP BY YEAR_MONTH
            ORDER BY YEAR_MONTH DESC
            LIMIT 36
        """

        columns = [
            "month", "income", "expenses", "net_cash_flow"
        ]

    elif tool == "category_spending":
        filters.append("SIGNED_AMOUNT < 0")

        if category:
            filters.append("LOWER(CATEGORY) = LOWER(?)")
            params.append(category)

        where = " AND ".join(filters)

        sql = f"""
            SELECT
                CATEGORY,
                COUNT(*) AS TRANSACTIONS,
                ROUND(SUM(-SIGNED_AMOUNT), 2) AS TOTAL_SPENT
            FROM {TABLE}
            WHERE {where}
            GROUP BY CATEGORY
            ORDER BY TOTAL_SPENT DESC
            LIMIT 30
        """

        columns = [
            "category", "transactions", "total_spent"
        ]

    elif tool == "high_spending_months":
        # Compare monthly expenses with the overall monthly average.
        # If a month is specified, return that month's data
        # regardless of whether it exceeds the 2x threshold.

        params = [month] if month else []

        month_filter = (
            "WHERE m.YEAR_MONTH = ?"
            if month
            else "WHERE m.EXPENSES > 2 * b.AVG_EXPENSES"
        )

        sql = f"""
            WITH monthly AS (
                SELECT
                    YEAR_MONTH,
                    ROUND(
                        SUM(
                            IF(SIGNED_AMOUNT < 0,
                                -SIGNED_AMOUNT, 0)
                        ), 2
                    ) AS EXPENSES
                FROM {TABLE}
                WHERE COALESCE(
                    IS_TRANSFER_CANDIDATE, FALSE
                ) = FALSE
                GROUP BY YEAR_MONTH
            ),
            baseline AS (
                SELECT AVG(EXPENSES) AS AVG_EXPENSES
                FROM monthly
            )
            SELECT
                m.YEAR_MONTH,
                m.EXPENSES,
                ROUND(b.AVG_EXPENSES, 2),
                IF(
                    m.EXPENSES > 2 * b.AVG_EXPENSES,
                    TRUE,
                    FALSE
                ) AS IS_UNUSUALLY_HIGH
            FROM monthly m
            CROSS JOIN baseline b
            {month_filter}
            ORDER BY m.EXPENSES DESC
            LIMIT 24
        """

        columns = [
            "month",
            "expenses",
            "average_monthly_expenses",
            "is_unusually_high",
        ]

    elif tool == "largest_expenses":
        filters.append("SIGNED_AMOUNT < 0")
        where = " AND ".join(filters)

        sql = f"""
            SELECT
                TRANSACTION_DATE,
                DESCRIPTION,
                CATEGORY,
                ROUND(-SIGNED_AMOUNT, 2) AS EXPENSE
            FROM {TABLE}
            WHERE {where}
            ORDER BY EXPENSE DESC
            LIMIT 15
        """

        columns = [
            "date", "merchant", "category", "amount"
        ]

    else:
        raise ValueError("Unsupported analytics tool")

    conn = get_duckdb_connection()

    try:
        cursor = conn.cursor()

        try:
            # FIX: The parameter count now matches SQL placeholders.
            cursor.execute(sql, tuple(params))

            rows = [
                dict(
                    zip(
                        columns,
                        [
                            str(value) if value is not None else None
                            for value in row
                        ],
                    )
                )
                for row in cursor.fetchall()
            ]

            if tool == "high_spending_months":
                for item in rows:
                    cursor.execute(
                        f"""
                        SELECT
                            DESCRIPTION,
                            CATEGORY,
                            ROUND(-SIGNED_AMOUNT, 2)
                        FROM {TABLE}
                        WHERE YEAR_MONTH = ?
                          AND SIGNED_AMOUNT < 0
                          AND COALESCE(
                              IS_TRANSFER_CANDIDATE, FALSE
                          ) = FALSE
                        ORDER BY -SIGNED_AMOUNT DESC
                        LIMIT 1
                        """,
                        (item["month"],),
                    )

                    biggest = cursor.fetchone()

                    if biggest:
                        item["largest_expense"] = {
                            "merchant": str(biggest[0]),
                            "category": str(biggest[1]),
                            "amount": str(biggest[2]),
                        }

            return rows

        finally:
            cursor.close()

    finally:
        conn.close()


def explain_results(client, question, tool, rows):
    """Generate a data-grounded financial explanation."""

    if not rows:
        return (
            "No matching financial records were returned. "
            "I cannot determine the answer from the available data."
        )

    prompt = (
        "You are FinPilotAI, a personal finance analysis assistant. "
        "Answer using ONLY the DuckDB query results below. "
        "Mention relevant amounts, months, and transactions. "
        "Do not invent spending causes or financial values. "
        "If the tool is high_spending_months, explain the monthly "
        "spending compared with the overall average and identify "
        "the largest expense when available. "
        "The is_unusually_high flag indicates whether expenses "
        "exceed twice the monthly average. "
        "Do not claim that a month is unusually high if the flag "
        "is false. "
        "A single largest expense does not necessarily explain "
        "the entire spending increase. "
        "Be clear and concise.\n\n"
        "User question: " + question + "\n"
        "Selected tool: " + tool + "\n"
        "DuckDB results: " + json.dumps(rows, default=str)
    )

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0
        ),
    )

    return (
        response.text
        or "Gemini did not return a text explanation."
    )


def main():
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        print("GEMINI_API_KEY is missing from the .env file.")
        return

    client = genai.Client(api_key=api_key)

    if len(sys.argv) > 1 and sys.argv[1] == "--test-gemini":
        question = (
            "Why was my spending unusually high in June 2019?"
        )

        print("Testing Gemini tool selection for:", question)

        try:
            tool, month, category = choose_tool(
                client, question
            )

            print("Selected tool:", tool)
            print("Month:", month)
            print("Category:", category)

            if tool == "high_spending_months" and month == "2019-06":
                print("Gemini tool selection test passed.")
            else:
                print("Gemini returned an unexpected selection.")

        except Exception as exc:
            print(
                "Gemini tool selection test failed:",
                type(exc).__name__,
                str(exc),
            )

        return

    print(
        "FinPilotAI Expense Analysis Agent "
        "(type quit to exit)"
    )

    while True:
        try:
            question = input("\nYou: ").strip()

        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if question.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break

        if not question:
            continue

        try:
            tool, month, category = choose_tool(
                client, question
            )

            print(
                "Selected tool:", tool,
                "| month:", month,
                "| category:", category,
            )

            print("Fetching financial results from DuckDB...")

            rows = run_tool(tool, month, category)

            print(
                "\nFinPilotAI:",
                explain_results(
                    client, question, tool, rows
                ),
            )

        except Exception as exc:
            print(
                "Unable to complete this request:",
                type(exc).__name__,
                str(exc),
            )


if __name__ == "__main__":
    main()

