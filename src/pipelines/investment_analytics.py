"""
FinPilotAI Investment Analytics Engine.

Uses synthetic investment holdings and supplied
historical monthly market prices.

All monetary calculations use Decimal.
No live prices or future predictions.
"""

import re
from datetime import date
from decimal import Decimal, ROUND_HALF_UP

from duckdb_connection import get_duckdb_connection


CENT = Decimal("0.01")
ZERO = Decimal("0.00")
CONCENTRATION_THRESHOLD = Decimal("25")


def rounded(value):
    return value.quantize(
        CENT,
        rounding=ROUND_HALF_UP
    )


def percentage(numerator, denominator):
    if denominator == 0:
        return None

    return rounded(
        numerator / denominator * 100
    )


def validate_month(month):
    if month is None:
        return None

    if not isinstance(month, str):
        raise ValueError("Month must use YYYY-MM format.")

    if not re.fullmatch(
        r"\d{4}-(0[1-9]|1[0-2])",
        month
    ):
        raise ValueError("Month must use YYYY-MM format.")

    return date.fromisoformat(month + "-01")


def normalize_ticker(ticker):
    if ticker is None:
        return None

    if not isinstance(ticker, str):
        raise ValueError("Invalid stock ticker.")

    ticker = ticker.strip().upper()

    if ticker == "BRK-B":
        ticker = "BRK.B"

    if not re.fullmatch(
        r"[A-Z][A-Z0-9.]{0,9}",
        ticker
    ):
        raise ValueError("Invalid stock ticker.")

    return ticker


def query_rows(sql, params=None):
    conn = get_duckdb_connection()

    try:
        cursor = conn.execute(
            sql,
            params or []
        )

        columns = [
            column[0]
            for column in cursor.description
        ]

        return [
            dict(zip(columns, row))
            for row in cursor.fetchall()
        ]

    finally:
        conn.close()


def portfolio_summary(month=None):
    price_date = validate_month(month)

    result = {
        "tool": "portfolio_summary",
        "status": "ok",
        "month": month,
        "rows": []
    }

    if price_date is None:
        result["status"] = "needs_month"
        return result

    rows = query_rows(
        """
        SELECT
            h.user_id,
            h.account_id,
            h.as_of_date,
            h.ticker,
            h.quantity,
            h.total_cost_basis,
            h.average_cost_per_share,
            h.currency,
            m.price_date,
            m.close_price
        FROM INVESTMENTS.PORTFOLIO_HOLDINGS h
        LEFT JOIN MARKET.HISTORICAL_STOCK_PRICES m
            ON h.ticker = m.ticker
            AND m.price_date = ?
        ORDER BY h.ticker
        """,
        [price_date]
    )

    if not rows:
        result["status"] = "no_holdings"
        return result

    scopes = {
        (
            row["user_id"],
            row["account_id"],
            row["as_of_date"],
            row["currency"]
        )
        for row in rows
    }

    if len(scopes) != 1:
        raise ValueError(
            "Multiple portfolio scopes are not supported."
        )

    snapshot_date = rows[0]["as_of_date"]
    currency = rows[0]["currency"]

    if currency != "USD":
        raise ValueError(
            "Only USD portfolios are supported."
        )

    if len({r["ticker"] for r in rows}) != len(rows):
        raise ValueError("Duplicate portfolio holdings.")

    result["snapshot_date"] = snapshot_date
    result["currency"] = currency

    snapshot_month = snapshot_date.replace(day=1)

    if price_date < snapshot_month:
        result["status"] = "before_snapshot"
        return result

    missing = [
        row["ticker"]
        for row in rows
        if row["close_price"] is None
    ]

    if missing:
        result["status"] = "missing_prices"
        result["missing_tickers"] = missing
        return result

    result["valuation_type"] = (
        "snapshot_month_estimate"
        if price_date == snapshot_month
        else "hypothetical_unchanged_holdings"
    )

    result["price_currency_assumption"] = "USD"

    holdings = []

    for row in rows:
        quantity = row["quantity"]
        cost = row["total_cost_basis"]
        close = row["close_price"]

        if quantity <= 0 or cost < 0 or close <= 0:
            raise ValueError("Invalid holding or price.")

        market_value = rounded(quantity * close)
        gain = market_value - cost

        holdings.append({
            "ticker": row["ticker"],
            "quantity": quantity,
            "cost_basis": cost,
            "average_cost_per_share":
                row["average_cost_per_share"],
            "price_date": row["price_date"],
            "close_price": close,
            "market_value": market_value,
            "unrealized_gain_loss": gain,
            "gain_loss_percent": percentage(gain, cost)
        })

    total_cost = sum(
        (r["cost_basis"] for r in holdings),
        ZERO
    )

    total_value = sum(
        (r["market_value"] for r in holdings),
        ZERO
    )

    total_gain = total_value - total_cost

    for row in holdings:
        row["market_weight_percent"] = percentage(
            row["market_value"],
            total_value
        )

        row["cost_weight_percent"] = percentage(
            row["cost_basis"],
            total_cost
        )

    result["rows"] = holdings

    result["summary"] = {
        "holding_count": len(holdings),
        "total_cost_basis": total_cost,
        "total_market_value": total_value,
        "total_unrealized_gain_loss": total_gain,
        "gain_loss_percent": percentage(
            total_gain,
            total_cost
        )
    }

    return result


def holding_performance(ticker=None, month=None):
    ticker = normalize_ticker(ticker)

    result = portfolio_summary(month)
    result["tool"] = "holding_performance"
    result["ticker"] = ticker

    if result["status"] != "ok":
        return result

    if ticker is not None:
        result["rows"] = [
            row for row in result["rows"]
            if row["ticker"] == ticker
        ]

        if not result["rows"]:
            result["status"] = "no_matching_holding"

    # Summary, if present, refers to the full portfolio.
    return result


def portfolio_allocation(month=None):
    result = portfolio_summary(month)
    result["tool"] = "portfolio_allocation"

    if result["status"] == "ok":
        result["rows"].sort(
            key=lambda row: row["market_value"],
            reverse=True
        )

    return result


def concentration_risk(month=None):
    result = portfolio_allocation(month)
    result["tool"] = "concentration_risk"

    if result["status"] != "ok":
        return result

    rows = result["rows"]
    total = result["summary"]["total_market_value"]

    top_three_value = sum(
        (r["market_value"] for r in rows[:3]),
        ZERO
    )

    flagged = [
        row["ticker"]
        for row in rows
        if row["market_value"] * 100
        >= total * CONCENTRATION_THRESHOLD
    ]

    result["concentration"] = {
        "largest_holding": rows[0]["ticker"],
        "largest_weight_percent":
            rows[0]["market_weight_percent"],
        "top_three_weight_percent":
            percentage(top_three_value, total),
        "threshold_percent": CONCENTRATION_THRESHOLD,
        "flagged_holdings": flagged
    }

    return result


def stock_performance(
    ticker=None,
    start_month=None,
    end_month=None
):
    ticker = normalize_ticker(ticker)
    start = validate_month(start_month)
    end = validate_month(end_month)

    result = {
        "tool": "stock_performance",
        "ticker": ticker,
        "start_month": start_month,
        "end_month": end_month,
        "status": "ok",
        "rows": []
    }

    if ticker is None:
        result["status"] = "needs_ticker"
        return result

    if start is None or end is None:
        result["status"] = "needs_period"
        return result

    if start >= end:
        raise ValueError(
            "Start month must precede end month."
        )

    rows = query_rows(
        """
        SELECT
            ticker,
            company_name,
            price_date,
            close_price
        FROM MARKET.HISTORICAL_STOCK_PRICES
        WHERE ticker = ?
          AND price_date IN (?, ?)
        ORDER BY price_date
        """,
        [ticker, start, end]
    )

    if len(rows) != 2:
        result["status"] = "missing_prices"
        return result

    start_price = rows[0]["close_price"]
    end_price = rows[1]["close_price"]

    if start_price <= 0 or end_price <= 0:
        raise ValueError("Invalid historical price.")

    change = end_price - start_price

    result["rows"] = rows

    result["summary"] = {
        "start_price": start_price,
        "end_price": end_price,
        "price_change": change,
        "price_return_percent": percentage(
            change,
            start_price
        )
    }

    return result


def trade_history(ticker=None):
    ticker = normalize_ticker(ticker)

    rows = query_rows(
        """
        SELECT
            trade_id,
            user_id,
            account_id,
            trade_date,
            ticker,
            side,
            quantity,
            price_per_share,
            gross_amount,
            fee,
            cash_amount_abs,
            currency
        FROM INVESTMENTS.INVESTMENT_TRADES
        WHERE (? IS NULL OR ticker = ?)
        ORDER BY trade_date DESC, trade_id DESC
        """,
        [ticker, ticker]
    )

    return {
        "tool": "trade_history",
        "ticker": ticker,
        "status": "ok" if rows else "no_data",
        "rows": rows
    }


if __name__ == "__main__":
    from pprint import pprint

    pprint(portfolio_summary("2025-12"))
    pprint(concentration_risk("2025-12"))
    pprint(
        stock_performance(
            "AAPL",
            "2025-12",
            "2026-10"
        )
    )
