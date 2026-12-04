"""Historical investment analytics dashboard."""

from decimal import Decimal

import pandas as pd
import streamlit as st

from orchestrator import execute_route, make_route
from duckdb_connection import get_duckdb_connection


def money(value):

    if value is None:
        return "N/A"

    amount = Decimal(str(value))

    if amount < 0:
        return f"-${abs(amount):,.2f}"

    return f"${amount:,.2f}"


def percent(value):

    if value is None:
        return "N/A"

    return f"{Decimal(str(value)):.2f}%"


def investment_tool(tool, **params):

    return execute_route(
        make_route("investment", tool, **params)
    )


def get_market_options():

    conn = get_duckdb_connection()

    try:

        tickers = conn.execute("""
            SELECT DISTINCT ticker
            FROM MARKET.HISTORICAL_STOCK_PRICES
            ORDER BY ticker
        """).fetchall()

        months = conn.execute("""
            SELECT DISTINCT
                strftime(price_date, '%Y-%m')
            FROM MARKET.HISTORICAL_STOCK_PRICES
            ORDER BY 1
        """).fetchall()

        return (
            [row[0] for row in tickers],
            [row[0] for row in months]
        )

    finally:
        conn.close()


def get_data(result):

    data = result.get("data")

    return data if isinstance(data, dict) else {}


def show_table(result):

    data = result.get("data")

    if isinstance(data, dict):

        rows = data.get("rows") or data.get("holdings")

    elif isinstance(data, list):

        rows = data

    else:

        rows = None

    if isinstance(rows, list) and rows:

        st.dataframe(
            pd.DataFrame(rows),
            hide_index=True,
            width="stretch"
        )


def show_agent_result(result):

    st.caption(
        "Agent: " + str(
            result.get("agent_name")
            or "Investment Analysis Agent"
        )
    )

    st.caption(
        "Tool: " + str(
            result.get("tool") or "Unavailable"
        )
    )

    with st.container(border=True):
        st.text(result["answer"])


def investment_page(months, month_label):

    st.title("Investment Analysis")

    st.caption(
        "Analyze historical portfolio performance, "
        "asset allocation and investment risk."
    )

    st.info(
        "This dashboard uses synthetic holdings "
        "and historical stock prices. "
        "It does not provide live valuations."
    )

    if not months:
        st.warning("No portfolio valuation periods available.")
        return

    month = st.selectbox(
        "Portfolio valuation period",
        months,
        index=(
            months.index("2025-12")
            if "2025-12" in months else 0
        ),
        format_func=month_label,
        key="investment_month"
    )

    result = investment_tool(
        "portfolio_summary",
        month=month
    )

    data = get_data(result)

    summary = data.get("summary") or {}

    if not summary:
        st.warning(result["answer"])
        return

    cost = summary.get("total_cost_basis")
    value = summary.get("total_market_value")
    gain = summary.get("total_unrealized_gain_loss")
    gain_percent = summary.get("gain_loss_percent")

    a, b, c, d = st.columns(4)

    a.metric("Total Cost Basis", money(cost))
    b.metric("Portfolio Value", money(value))
    c.metric("Unrealized Gain / Loss", money(gain))
    d.metric("Gain Percentage", percent(gain_percent))

    st.caption(
        "Portfolio holdings: "
        + str(summary.get("holding_count", "N/A"))
    )

    if month > "2025-12":

        st.warning(
            "Hypothetical valuation assuming the "
            "December 2025 holdings remain unchanged."
        )

    st.divider()

    st.subheader("Portfolio Value vs Cost Basis")

    if cost is not None and value is not None:

        chart = pd.DataFrame({
            "Type": ["Cost Basis", "Market Value"],
            "Amount": [float(cost), float(value)]
        })

        st.bar_chart(
            chart,
            x="Type",
            y="Amount",
            color="#31594D"
        )

    st.subheader("Portfolio Holdings")

    show_table(result)

    with st.expander("Complete portfolio valuation"):
        st.text(result["answer"])

    st.divider()

    tickers, market_months = get_market_options()

    allocation_tab, risk_tab, stock_tab, trades_tab = st.tabs([
        "Portfolio Allocation",
        "Concentration Risk",
        "Stock Performance",
        "Trade History"
    ])

    with allocation_tab:

        st.subheader("Portfolio Allocation")

        allocation = investment_tool(
            "portfolio_allocation",
            month=month
        )

        show_table(allocation)
        show_agent_result(allocation)

    with risk_tab:

        st.subheader("Portfolio Concentration Risk")

        risk = investment_tool(
            "concentration_risk",
            month=month
        )

        concentration = (
            get_data(risk).get("concentration") or {}
        )

        if concentration:

            a, b = st.columns(2)

            a.metric(
                "Largest Holding Weight",
                percent(
                    concentration.get(
                        "largest_weight_percent"
                    )
                )
            )

            b.metric(
                "Top Three Holdings Weight",
                percent(
                    concentration.get(
                        "top_three_weight_percent"
                    )
                )
            )

            st.caption(
                "Largest holding: "
                + str(
                    concentration.get(
                        "largest_holding", "N/A"
                    )
                )
            )

        show_agent_result(risk)

        st.caption(
            "Concentration thresholds are illustrative "
            "and do not constitute investment advice."
        )

    with stock_tab:

        st.subheader("Individual Stock Analysis")

        if tickers and market_months:

            ticker = st.selectbox(
                "Select stock",
                tickers,
                key="investment_ticker"
            )

            holding = investment_tool(
                "holding_performance",
                ticker=ticker,
                month=month
            )

            show_agent_result(holding)

            st.divider()

            st.subheader("Historical Stock Price Performance")

            left, right = st.columns(2)

            with left:

                start = st.selectbox(
                    "Start period",
                    market_months,
                    index=(
                        market_months.index("2025-12")
                        if "2025-12" in market_months
                        else 0
                    ),
                    format_func=month_label,
                    key="investment_start"
                )

            with right:

                end = st.selectbox(
                    "End period",
                    market_months,
                    index=len(market_months) - 1,
                    format_func=month_label,
                    key="investment_end"
                )

            if start > end:

                st.warning(
                    "Start period must not be "
                    "after the end period."
                )

            else:

                performance = investment_tool(
                    "stock_performance",
                    ticker=ticker,
                    start_month=start,
                    end_month=end
                )

                stock_summary = (
                    get_data(performance).get("summary")
                    or {}
                )

                if stock_summary:

                    x, y, z = st.columns(3)

                    x.metric(
                        "Starting Price",
                        money(
                            stock_summary.get("start_price")
                        )
                    )

                    y.metric(
                        "Ending Price",
                        money(
                            stock_summary.get("end_price")
                        )
                    )

                    z.metric(
                        "Historical Price Return",
                        percent(
                            stock_summary.get(
                                "price_return_percent"
                            )
                        )
                    )

                show_table(performance)
                show_agent_result(performance)

        else:

            st.info("No historical stock records available.")

    with trades_tab:

        st.subheader("Investment Trade History")

        trade_ticker = st.selectbox(
            "Filter trade history",
            ["All stocks"] + tickers,
            key="investment_trade_ticker"
        )

        params = (
            {} if trade_ticker == "All stocks"
            else {"ticker": trade_ticker}
        )

        trades = investment_tool(
            "trade_history",
            **params
        )

        show_table(trades)
        show_agent_result(trades)

    st.divider()

    st.subheader("Investment Analysis Agent")

    show_agent_result(result)

    st.caption(
        "Historical demonstration data only. "
        "Unrealized gains are not realized profits. "
        "Dividends, taxes and transaction fees "
        "may not be reflected in performance figures."
    )
