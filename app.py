"""FinPilotAI local financial application."""

import sys
from pathlib import Path
from datetime import datetime
from decimal import Decimal

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent

sys.path.insert(0, str(ROOT / "src" / "pipelines"))
sys.path.insert(0, str(ROOT / "src" / "orchestration"))

st.set_page_config(
    page_title="FinPilotAI",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

from orchestrator import ask, execute_route, make_route
from duckdb_connection import get_duckdb_connection


def money(value):
    amount = Decimal(str(value))
    if amount < 0:
        return f"-${abs(amount):,.2f}"
    return f"${amount:,.2f}"


def month_label(month):
    return datetime.strptime(
        month, "%Y-%m"
    ).strftime("%B %Y")


def available_months():
    conn = get_duckdb_connection()

    try:
        rows = conn.execute("""
            SELECT DISTINCT year_month
            FROM RAW.PERSONAL_TRANSACTIONS
            WHERE year_month IS NOT NULL
            ORDER BY year_month DESC
        """).fetchall()

        return [row[0] for row in rows]

    finally:
        conn.close()


def overview_page():

    st.title("Financial Overview")

    st.caption(
        "Monitor historical income, expenses "
        "and financial health."
    )

    months = available_months()

    if not months:
        st.info("No transaction data available.")
        return

    default = (
        months.index("2019-07")
        if "2019-07" in months
        else 0
    )

    month = st.selectbox(
        "Select financial period",
        months,
        index=default,
        format_func=month_label
    )

    result = execute_route(
        make_route(
            "expense",
            "monthly_summary",
            month=month
        )
    )

    if not result["data"]:
        st.info("No matching financial records.")
        return

    row = result["data"][0]

    income = Decimal(str(row["income"]))
    expenses = Decimal(str(row["expenses"]))
    net = Decimal(str(row["net_cash_flow"]))

    savings_rate = (
        net / income * 100
        if income > 0
        else None
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Income", money(income))
    col2.metric("Total Expenses", money(expenses))
    col3.metric("Net Cash Flow", money(net))
    col4.metric(
        "Savings Rate",
        f"{savings_rate:.2f}%"
        if savings_rate is not None
        else "N/A"
    )

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("Income vs Expenses")

        chart = pd.DataFrame({
            "Type": ["Income", "Expenses"],
            "Amount": [float(income), float(expenses)]
        })

        st.bar_chart(
            chart,
            x="Type",
            y="Amount",
            color="#31594D"
        )

    with right:

        st.subheader("Cash Flow Insights")

        if net > 0:
            st.success("Positive monthly cash flow")
        elif net < 0:
            st.warning("Monthly cash flow deficit")
        else:
            st.info("Balanced monthly cash flow")

        st.write(
            "Income:", money(income)
        )

        st.write(
            "Expenses:", money(expenses)
        )

        st.write(
            "Remaining cash flow:", money(net)
        )

    st.divider()

    st.subheader("Spending by Category")

    categories = execute_route(
        make_route(
            "expense",
            "category_spending",
            month=month
        )
    )

    if categories["data"]:

        st.dataframe(
            categories["data"],
            width="stretch",
            hide_index=True
        )

    else:
        st.info("No category spending available.")

    st.subheader("Financial Health Assessment")

    risk = execute_route(
        make_route(
            "risk",
            "monthly_health",
            month=month
        )
    )

    st.text(risk["answer"])

    st.caption(
        "Historical demonstration data. "
        "Potential transfers are excluded "
        "from financial calculations."
    )



QUICK_QUESTIONS = {
    "Expense Analysis": {
        "Monthly income and expenses":
            "How much did I spend in {month}?",
        "Spending by category":
            "Show category spending for {month}",
        "Largest expenses":
            "Show my largest expenses in {month}",
        "Unusually high spending months":
            "Show high spending months",
    },
    "Budget Planning": {
        "Grocery budget status":
            "Did I exceed my grocery budget in {month}?",
        "Complete budget overview":
            "Show my budget overview for {month}",
        "Suggested grocery budget":
            "Suggest a grocery budget for {month}",
    },
    "Subscription Analysis": {
        "Potential subscriptions":
            "Show my subscriptions",
        "Monthly subscription spending":
            "Show subscription spending for {month}",
        "Netflix payment history":
            "Show Netflix payment history",
    },
    "Financial Insights and Risk": {
        "Monthly financial health":
            "Show financial health for {month}",
        "Cash flow deficits":
            "Show my cash flow deficits",
        "Unusual spending":
            "Which months had unusually high spending?",
        "Budget risk assessment":
            "Show budget risk for {month}",
    },
    "Investment Analysis": {
        "Portfolio valuation":
            "What was my portfolio worth in {month}?",
        "Portfolio allocation":
            "Show portfolio allocation for {month}",
        "Portfolio concentration risk":
            "Show portfolio concentration risk for {month}",
        "Apple holding performance":
            "Show AAPL holding performance for {month}",
        "Apple historical stock performance":
            "Show AAPL stock performance from December 2025 to October 2026",
        "Investment trade history":
            "Show my trade history",
    },
    "Document RAG": {
        "Search payment due date":
            "Search documents for payment due date",
        "Search interest rates":
            "Search documents for interest rate",
        "Search annual fees":
            "Search documents for annual fee",
        "Search investment information":
            "Search documents for portfolio allocation",
    },
}


def assistant_result(question):

    try:
        return ask(question)

    except ValueError as exc:
        answer = "Input error: " + str(exc)

    except Exception as exc:
        answer = (
            "Unable to complete the request: "
            + type(exc).__name__
        )

    return {
        "status": "error",
        "agent_name": "Local Orchestrator",
        "tool": None,
        "data": None,
        "answer": answer
    }


def investment_months():

    conn = get_duckdb_connection()

    try:
        rows = conn.execute("""
            SELECT DISTINCT
                strftime(price_date, '%Y-%m') AS month
            FROM MARKET.HISTORICAL_STOCK_PRICES
            WHERE strftime(price_date, '%Y-%m') >= (
                SELECT strftime(MIN(as_of_date), '%Y-%m')
                FROM INVESTMENTS.PORTFOLIO_HOLDINGS
            )
            ORDER BY month DESC
        """).fetchall()

        return [row[0] for row in rows]

    finally:
        conn.close()


def show_answer_metrics(result):

    data = result.get("data")
    tool = result.get("tool")

    if isinstance(data, list) and data:
        row = data[0]

    elif isinstance(data, dict):
        row = data.get("summary") or {}
        if not row and data.get("rows"):
            row = data["rows"][0]

    else:
        return

    fields = {
        "monthly_summary": [
            ("Income", "income"),
            ("Expenses", "expenses"),
            ("Net Cash Flow", "net_cash_flow")
        ],
        "budget_status": [
            ("Budget", "budget"),
            ("Actual Spending", "spent"),
            ("Remaining Budget", "remaining")
        ],
        "subscription_spending": [
            ("Subscription Spending", "total_spent")
        ],
        "monthly_health": [
            ("Income", "income"),
            ("Expenses", "expenses"),
            ("Net Cash Flow", "net_cash_flow")
        ],
        "portfolio_summary": [
            ("Cost Basis", "total_cost_basis"),
            ("Market Value", "total_market_value"),
            ("Unrealized Gain / Loss",
             "total_unrealized_gain_loss")
        ]
    }

    selected = fields.get(tool, [])

    selected = [
        (label, key)
        for label, key in selected
        if key in row
    ]

    if not selected:
        return

    columns = st.columns(len(selected))

    for column, (label, key) in zip(columns, selected):

        value = row.get(key)

        column.metric(
            label,
            money(value) if value is not None else "N/A"
        )


def quick_analysis_page():

    st.subheader("Quick Financial Analysis")

    st.caption(
        "Choose a category and question. "
        "Results update automatically."
    )

    category = st.selectbox(
        "Select financial category",
        list(QUICK_QUESTIONS),
        key="quick_category"
    )

    questions = QUICK_QUESTIONS[category]

    selection = st.selectbox(
        "Select your question",
        list(questions),
        key="quick_question_" + category
    )

    template = questions[selection]

    if "{month}" in template:

        is_investment = category == "Investment Analysis"

        months = (
            investment_months()
            if is_investment
            else available_months()
        )

        if not months:
            st.warning("No financial periods available.")
            return

        preferred = (
            "2025-12" if is_investment else "2019-07"
        )

        month = st.selectbox(
            "Select financial period",
            months,
            index=(
                months.index(preferred)
                if preferred in months else 0
            ),
            format_func=month_label,
            key="quick_month_" + category
        )

        question = template.format(
            month=month_label(month)
        )

    else:
        question = template

    st.caption("Selected question: " + question)

    with st.spinner("Analyzing financial records..."):
        result = assistant_result(question)

    st.divider()

    st.subheader("Analysis Result")

    agent = (
        result.get("agent_name")
        or "Local Orchestrator"
    )

    st.caption("Agent: " + agent)

    if result.get("tool"):
        st.caption("Tool: " + result["tool"])

    if result.get("status") == "error":
        st.error(result["answer"])
        return

    if result.get("status") == "unsupported":
        st.warning(result["answer"])
        return

    show_answer_metrics(result)

    with st.container(border=True):
        st.text(result["answer"])

    st.caption(
        "Local analysis using historical demonstration data."
    )



def document_aware_chat_result(question):

    import os
    from dotenv import load_dotenv

    # Preserve the original financial routing.
    result = assistant_result(question)

    if (
        result.get("agent") != "document"
        or result.get("status") != "executed"
    ):
        return result

    load_dotenv(ROOT / ".env")

    enabled = (
        os.getenv("FINPILOT_GEMINI_RAG", "")
        .strip()
        .lower() == "true"
    )

    filename = os.getenv(
        "FINPILOT_GEMINI_DOCUMENT", ""
    ).strip()

    if not enabled or not filename:
        return result

    from src.agents.document_rag_agent import (
        answer_question,
        render_results
    )

    params = result.get("params") or {}

    query = params.get("query") or question

    requested_file = params.get("filename")

    if requested_file and requested_file != filename:
        return result

    try:
        data = answer_question(
            query,
            filename=filename,
            allow_external=True
        )

        status = data.get("status")

        if status == "answered":

            lines = []

            for citation in data.get("citations", []):
                lines.extend([
                    citation["quote"],
                    "",
                    (
                        "Source: "
                        + citation["filename"]
                        + " | PDF page "
                        + str(citation["page_number"])
                    ),
                    ""
                ])

            lines.append(
                "Verify financial information against "
                "the original document."
            )

            return {
                **result,
                "mode": "gemini",
                "data": data,
                "answer": "\n".join(lines)
            }

        return {
            **result,
            "answer": (
                render_results(data)
                + "\n\n"
                + result["answer"]
            )
        }

    except Exception as exc:

        return {
            **result,
            "answer": (
                "Document answer temporarily unavailable. "
                "Relevant sources are provided below.\n\n"
                + result["answer"]
            )
        }


def chat_analysis_page():

    st.subheader("Financial Chat")

    st.caption(
        "Type a supported financial question. "
        "The orchestrator selects the appropriate agent."
    )

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    if st.button("Clear conversation"):
        st.session_state.chat_history = []

    with st.container():
        question = st.chat_input(
            "Ask FinPilotAI a financial question..."
        )

    if question:

        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })

        with st.spinner("Analyzing financial records..."):
            result = document_aware_chat_result(question)

        st.session_state.chat_history.append({
            "role": "assistant",
            "agent": (
                result.get("agent_name")
                or "Local Orchestrator"
            ),
            "tool": result.get("tool"),
            "content": result["answer"]
        })

        st.session_state.chat_history = (
            st.session_state.chat_history[-40:]
        )

    history = st.session_state.chat_history

    if not history:
        st.info(
            "Try asking: How much did I spend in July 2019?"
        )

    else:

        st.caption("Conversation - newest exchange first")

        for index in range(len(history) - 2, -1, -2):

            for message in history[index:index + 2]:

                with st.chat_message(message["role"]):

                    if message.get("agent"):
                        st.caption(
                            "Agent: " + message["agent"]
                        )

                    if message.get("tool"):
                        st.caption(
                            "Tool: " + message["tool"]
                        )

                    st.text(message["content"])


def assistant_page():

    st.title("FinPilotAI Assistant")

    st.caption(
        "One assistant. Six specialized financial agents."
    )

    st.info(
        "Financial insights are grounded in historical data. "
        "Authorized document questions use Gemini and "
        "validated PDF evidence."
    )

    mode = st.radio(
        "Assistant mode",
        ["Quick Analysis", "AI Chat", "Financial Pulse"],
        horizontal=True,
        label_visibility="collapsed"
    )

    if mode == "Quick Analysis":
        quick_analysis_page()

    elif mode == "AI Chat":
        chat_analysis_page()

    elif mode == "Financial Pulse":
        from src.ui.financial_pulse import financial_pulse_page

        financial_pulse_page(
            available_months(),
            month_label
        )


st.sidebar.title("📊 FinPilotAI")

st.sidebar.caption(
    "Intelligent Financial Analytics"
)

st.sidebar.divider()

page = st.sidebar.radio(
    "Workspace",
    [
        "Overview",
        "AI Assistant",
        "Expenses",
        "Budget",
        "Subscriptions",
        "Risk Analysis",
        "Investments",
        "Documents",
        "Reports"
    ]
)

st.sidebar.divider()

st.sidebar.success("Local Mode Active")

st.sidebar.caption(
    "Powered by DuckDB and Streamlit"
)

st.sidebar.caption(
    "6 specialized agents | 21 approved tools"
)

st.sidebar.caption(
    "Historical demonstration datasets"
)

st.sidebar.caption(
    "No external AI requests"
)

try:

    if page == "Overview":
        overview_page()

    elif page == "AI Assistant":
        assistant_page()

    elif page == "Expenses":
        from src.ui.expense_page import expenses_page

        expenses_page(
            available_months(),
            month_label
        )

    elif page == "Budget":
        from src.ui.budget_page import budget_page

        budget_page(
            available_months(),
            month_label
        )

    elif page == "Subscriptions":
        from src.ui.subscription_page import subscriptions_page

        subscriptions_page(
            available_months(),
            month_label
        )

    elif page == "Risk Analysis":
        from src.ui.risk_page import risk_page

        risk_page(
            available_months(),
            month_label
        )

    elif page == "Investments":
        from src.ui.investment_page import investment_page

        investment_page(
            investment_months(),
            month_label
        )

    elif page == "Documents":
        from src.ui.document_page import document_page

        document_page()

    elif page == "Reports":
        from src.ui.report_page import report_page

        report_page(
            available_months(),
            month_label
        )

    else:

        st.title(page)

        st.info(
            "This dedicated dashboard is "
            "under development."
        )

        st.write(
            "Existing financial analysis tools "
            "are available through the AI Assistant."
        )

except Exception as exc:

    st.error(
        "Unable to load this page: "
        + type(exc).__name__
    )

    st.info(
        "Check the local databases and configuration."
    )

    print(
        f"FinPilotAI page error: {type(exc).__name__}: {exc}",
        file=sys.stderr
    )
