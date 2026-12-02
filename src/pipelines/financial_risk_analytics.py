"""
FinPilotAI Financial Risk Analytics Engine.

Calculates financial health indicators using DuckDB.
All financial calculations exclude potential transfers.
"""

import re

from duckdb_connection import get_duckdb_connection


MONTHLY_RISK_SQL = """
WITH monthly AS (
    SELECT
        YEAR_MONTH AS month,

        COUNT(*) AS transaction_count,

        SUM(
            CASE
                WHEN SIGNED_AMOUNT > 0
                THEN SIGNED_AMOUNT
                ELSE 0
            END
        ) AS income,

        SUM(
            CASE
                WHEN SIGNED_AMOUNT < 0
                THEN -SIGNED_AMOUNT
                ELSE 0
            END
        ) AS expenses,

        SUM(SIGNED_AMOUNT) AS net_cash_flow

    FROM RAW.PERSONAL_TRANSACTIONS

    WHERE COALESCE(IS_TRANSFER_CANDIDATE, FALSE) = FALSE
      AND YEAR_MONTH IS NOT NULL

    GROUP BY YEAR_MONTH
),

historical AS (
    SELECT
        *,
        AVG(expenses) OVER () AS historical_avg_expenses
    FROM monthly
),

risk_metrics AS (
    SELECT
        month,
        transaction_count,
        income,
        expenses,
        net_cash_flow,

        CAST(
            ROUND(
                100.0 * net_cash_flow / NULLIF(income, 0),
                2
            ) AS DECIMAL(18, 2)
        ) AS savings_rate,

        CAST(
            ROUND(
                100.0 * expenses / NULLIF(income, 0),
                2
            ) AS DECIMAL(18, 2)
        ) AS expense_to_income_ratio,

        CAST(
            ROUND(historical_avg_expenses, 2)
            AS DECIMAL(18, 2)
        ) AS historical_avg_expenses,

        expenses > 2 * historical_avg_expenses
            AS high_spending,

        CASE
            WHEN net_cash_flow < 0 THEN 'DEFICIT'
            WHEN net_cash_flow > 0 THEN 'SURPLUS'
            ELSE 'BALANCED'
        END AS cash_flow_status

    FROM historical
),

ranked_expenses AS (
    SELECT
        YEAR_MONTH AS month,
        DESCRIPTION AS merchant,
        CATEGORY AS category,
        -SIGNED_AMOUNT AS largest_expense,

        ROW_NUMBER() OVER (
            PARTITION BY YEAR_MONTH
            ORDER BY
                -SIGNED_AMOUNT DESC,
                TRANSACTION_DATE,
                DESCRIPTION,
                CATEGORY
        ) AS expense_rank

    FROM RAW.PERSONAL_TRANSACTIONS

    WHERE SIGNED_AMOUNT < 0
      AND COALESCE(IS_TRANSFER_CANDIDATE, FALSE) = FALSE
)

SELECT
    r.*,
    e.merchant AS largest_expense_merchant,
    e.category AS largest_expense_category,
    e.largest_expense

FROM risk_metrics r

LEFT JOIN ranked_expenses e
    ON r.month = e.month
   AND e.expense_rank = 1

WHERE (? IS NULL OR r.month = ?)
  AND (NOT ? OR r.high_spending)

ORDER BY r.month
"""


def validate_month(month):
    if month is None:
        return

    if not isinstance(month, str):
        raise ValueError("Month must use YYYY-MM format.")

    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", month):
        raise ValueError("Month must use YYYY-MM format.")


def _query_financial_risk(month=None, anomalies_only=False):
    validate_month(month)

    conn = get_duckdb_connection()

    try:
        cursor = conn.execute(
            MONTHLY_RISK_SQL,
            [month, month, anomalies_only]
        )

        columns = [
            column[0] for column in cursor.description
        ]

        return [
            dict(zip(columns, row))
            for row in cursor.fetchall()
        ]

    finally:
        conn.close()


def monthly_health(month=None):
    """Return financial health metrics for observed months."""

    return _query_financial_risk(
        month=month,
        anomalies_only=False
    )


def spending_anomalies(month=None):
    """Return months with unusually high historical spending."""

    return _query_financial_risk(
        month=month,
        anomalies_only=True
    )


if __name__ == "__main__":
    print("\nFINPILOTAI FINANCIAL RISK ANALYTICS")
    print("=" * 60)

    results = monthly_health("2019-07")

    for result in results:
        for key, value in result.items():
            print(f"{key}: {value}")

    print("\nSPENDING ANOMALIES")
    print("=" * 60)

    for result in spending_anomalies():
        print(
            result["month"],
            result["expenses"],
            result["largest_expense_merchant"],
            result["largest_expense"]
        )
