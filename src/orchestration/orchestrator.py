"""
FinPilotAI local multi-agent orchestrator.

Routes supported questions to approved financial tools.
Does not require Gemini or make external API requests.
"""

import importlib
from answer_formatter import format_rows
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

sys.path.insert(0, str(ROOT / "src" / "agents"))
sys.path.insert(0, str(ROOT / "src" / "pipelines"))

AGENTS = {
    "expense": "expense_analysis_agent",
    "budget": "budget_planning_agent",
    "subscription": "subscription_analysis_agent",
    "risk": "financial_insights_risk_agent",
    "investment": "investment_analysis_agent",
    "document": "document_rag_agent"
}

AGENT_NAMES = {
    "expense": "Expense Analysis Agent",
    "budget": "Budget Planning Agent",
    "subscription": "Subscription Analysis Agent",
    "risk": "Financial Insights & Risk Agent",
    "investment": "Investment Analysis Agent",
    "document": "Document RAG Agent"
}

# Each tool defines required and optional parameters.
TOOL_RULES = {
    "expense": {
        "monthly_summary": ({"month"}, set()),
        "category_spending": ({"month"}, {"category"}),
        "largest_expenses": ({"month"}, set()),
        "high_spending_months": (set(), set())
    },
    "budget": {
        "budget_status": ({"month", "category"}, set()),
        "budget_overview": ({"month"}, set()),
        "suggest_budget": ({"category"}, {"month"})
    },
    "subscription": {
        "subscription_candidates": (set(), {"month"}),
        "subscription_spending": (set(), {"month"}),
        "merchant_history": ({"merchant"}, {"month"})
    },
    "risk": {
        "monthly_health": (set(), {"month"}),
        "cash_flow_deficits": (set(), {"month"}),
        "spending_anomalies": (set(), {"month"}),
        "budget_risk": ({"month"}, set())
    },
    "investment": {
        "portfolio_summary": ({"month"}, set()),
        "holding_performance": ({"month"}, {"ticker"}),
        "portfolio_allocation": ({"month"}, set()),
        "concentration_risk": ({"month"}, set()),
        "stock_performance": (
            {"ticker", "start_month", "end_month"},
            set()
        ),
        "trade_history": (set(), {"ticker"})
    },
    "document": {
        "search": ({"query"}, {"filename"})
    }
}

MONTH_NAMES = {
    "january": 1,
    "february": 2,
    "march": 3,
    "april": 4,
    "may": 5,
    "june": 6,
    "july": 7,
    "august": 8,
    "september": 9,
    "october": 10,
    "november": 11,
    "december": 12
}

MONTH_NAMES.update({
    name[:3]: number
    for name, number in list(MONTH_NAMES.items())
})

MONTH_PATTERN = (
    r"(?:[0-9]{4}-[0-9]{2}|"
    r"(?:" + "|".join(MONTH_NAMES) + r")\s+[0-9]{4})"
)

CATEGORY = r"(?P<category>[a-z][a-z &'-]{0,60})"
MERCHANT = r"(?P<merchant>[a-z0-9][a-z0-9 &.'-]{0,60})"
TICKER = r"(?P<ticker>[a-z][a-z0-9.-]{0,9})"

EXAMPLES = [
    "How much did I spend in July 2019?",
    "Show category spending for July 2019",
    "Did I exceed my grocery budget in July 2019?",
    "Show my subscriptions",
    "Show Netflix payment history",
    "Show financial health for July 2019",
    "Which months had unusually high spending?",
    "What was my portfolio worth in December 2025?",
    "Show portfolio allocation for December 2025",
    "Search documents for payment due date"
]


def month_group(name="month"):
    return rf"(?P<{name}>{MONTH_PATTERN})"


def normalize_month(value):

    value = value.strip().lower()

    if re.fullmatch(r"[0-9]{4}-[0-9]{2}", value):
        year, month = map(int, value.split("-"))
    else:
        name, year = value.split()
        month = MONTH_NAMES[name]
        year = int(year)

    if not 1 <= year <= 9999 or not 1 <= month <= 12:
        raise ValueError("Invalid month. Use YYYY-MM.")

    return f"{year:04d}-{month:02d}"


def make_route(agent, tool, **params):
    return {
        "agent": agent,
        "tool": tool,
        "params": params
    }


M = month_group()

PATTERNS = [
    (
        rf"how much did i spend in {M}",
        "expense", "monthly_summary"
    ),
    (
        rf"show (?:monthly summary|expenses) for {M}",
        "expense", "monthly_summary"
    ),
    (
        rf"show category spending for {M}",
        "expense", "category_spending"
    ),
    (
        rf"how much did i spend on {CATEGORY} in {M}",
        "expense", "category_spending"
    ),
    (
        rf"show (?:my )?largest expenses in {M}",
        "expense", "largest_expenses"
    ),
    (
        r"show high spending months",
        "expense", "high_spending_months"
    ),
    (
        rf"did i exceed my {CATEGORY} budget in {M}",
        "budget", "budget_status"
    ),
    (
        rf"show (?:my )?budget overview for {M}",
        "budget", "budget_overview"
    ),
    (
        rf"suggest (?:a )?{CATEGORY} budget for {M}",
        "budget", "suggest_budget"
    ),
    (
        r"show (?:my )?subscriptions",
        "subscription", "subscription_candidates"
    ),
    (
        rf"show (?:my )?subscriptions for {M}",
        "subscription", "subscription_candidates"
    ),
    (
        rf"show subscription spending for {M}",
        "subscription", "subscription_spending"
    ),
    (
        rf"show {MERCHANT} payment history",
        "subscription", "merchant_history"
    ),
    (
        rf"show {MERCHANT} payment history for {M}",
        "subscription", "merchant_history"
    ),
    (
        rf"show (?:my )?financial health for {M}",
        "risk", "monthly_health"
    ),
    (
        r"show (?:my )?cash flow deficits",
        "risk", "cash_flow_deficits"
    ),
    (
        r"which months had unusually high spending",
        "risk", "spending_anomalies"
    ),
    (
        rf"show budget risk for {M}",
        "risk", "budget_risk"
    ),
    (
        rf"what was my portfolio worth in {M}",
        "investment", "portfolio_summary"
    ),
    (
        rf"show portfolio summary for {M}",
        "investment", "portfolio_summary"
    ),
    (
        rf"show portfolio allocation for {M}",
        "investment", "portfolio_allocation"
    ),
    (
        rf"show portfolio concentration risk for {M}",
        "investment", "concentration_risk"
    ),
    (
        rf"show {TICKER} holding performance for {M}",
        "investment", "holding_performance"
    ),
    (
        rf"show {TICKER} stock performance from "
        rf"{month_group('start_month')} to "
        rf"{month_group('end_month')}",
        "investment", "stock_performance"
    ),
    (
        r"show (?:my )?trade history",
        "investment", "trade_history"
    ),
    (
        rf"show {TICKER} trade history",
        "investment", "trade_history"
    ),
    (
        r"search (?:my )?documents for (?P<query>.+)",
        "document", "search"
    ),
    (
        r"find (?P<query>.+) in my pdf",
        "document", "search"
    )
]


def route_question(question, filename=None):

    if not isinstance(question, str):
        raise ValueError("Question must be text.")

    question = " ".join(question.split()).rstrip("?").strip()

    if not question or len(question) > 2000:
        raise ValueError("Enter a question of 1-2000 characters.")

    # Explicit document mode always stays local.
    if filename is not None:
        return make_route(
            "document",
            "search",
            query=question,
            filename=filename
        )

    for pattern, agent, tool in PATTERNS:

        match = re.fullmatch(
            pattern,
            question,
            flags=re.IGNORECASE
        )

        if not match:
            continue

        params = match.groupdict()

        for key in ("month", "start_month", "end_month"):
            if key in params:
                params[key] = normalize_month(params[key])

        if "ticker" in params:
            params["ticker"] = params["ticker"].upper()

        return make_route(agent, tool, **params)

    # Document-specific natural-language questions.
    # Existing supported financial intents take priority.
    if re.fullmatch(
        r"(?:what (?:is|was) (?:my |the )?|"
        r"when (?:is|was) (?:my |the )?|"
        r"tell me (?:my |the )?)"
        r"(?:credit card )?"
        r"(?:payment due date|payment deadline|"
        r"minimum payment(?: amount)?|"
        r"(?:total )?outstanding balance|"
        r"statement balance|late payment fee|annual fee)",
        question,
        flags=re.IGNORECASE
    ):
        return make_route(
            "document",
            "search",
            query=question
        )

    return make_route("unsupported", "unsupported")


def validate_route(route):

    if not isinstance(route, dict):
        raise ValueError("Invalid route.")

    if set(route) != {"agent", "tool", "params"}:
        raise ValueError("Invalid route fields.")

    agent = route["agent"]
    tool = route["tool"]
    params = route["params"]

    if not isinstance(agent, str) or agent not in AGENTS:
        raise ValueError("Unapproved agent.")

    if not isinstance(tool, str) or tool not in TOOL_RULES[agent]:
        raise ValueError("Unapproved tool.")

    if not isinstance(params, dict):
        raise ValueError("Invalid tool parameters.")

    required, optional = TOOL_RULES[agent][tool]

    if not required.issubset(params):
        raise ValueError("Missing required parameters.")

    if set(params) - required - optional:
        raise ValueError("Unexpected tool parameters.")

    for key, value in params.items():

        if value is None and key in optional:
            continue

        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Invalid parameter: {key}")

        if key in {"month", "start_month", "end_month"}:

            if not re.fullmatch(
                r"[0-9]{4}-(?:0[1-9]|1[0-2])",
                value
            ) or value.startswith("0000"):
                raise ValueError("Use a valid YYYY-MM month.")

        elif key == "ticker":

            if not re.fullmatch(
                r"[A-Za-z][A-Za-z0-9.-]{0,9}",
                value
            ):
                raise ValueError("Invalid stock ticker.")

        elif key == "query":

            if len(value) > 2000:
                raise ValueError("Document query is too long.")

        elif key == "filename":

            if len(value) > 255:
                raise ValueError("Invalid document filename.")

        elif len(value) > 100:
            raise ValueError(f"Parameter too long: {key}")

    if tool == "stock_performance":
        if params["start_month"] >= params["end_month"]:
            raise ValueError("Start month must precede end month.")


def render_local_rows(data, agent, tool):

    return format_rows(data, agent, tool)



def execute_route(route):

    validate_route(route)

    agent = route["agent"]
    tool = route["tool"]
    params = route["params"]

    module = importlib.import_module(AGENTS[agent])

    if agent in {"expense", "budget"}:

        data = module.run_tool(
            tool,
            params.get("month"),
            params.get("category")
        )

        answer = render_local_rows(data, agent, tool)

    elif agent == "subscription":

        data = module.run_tool(
            tool,
            month=params.get("month"),
            merchant=params.get("merchant")
        )

        answer = render_local_rows(data, agent, tool)

    elif agent == "risk":

        data = module.run_tool(
            tool,
            month=params.get("month")
        )

        answer = module.render_results(data)

    elif agent == "investment":

        data = module.run_tool(tool, **params)

        answer = module.render_results(data)

    else:

        data = module.answer_question(
            params["query"],
            filename=params.get("filename"),
            allow_external=False
        )

        answer = module.render_results(data)

    return {
        "status": "executed",
        "mode": "local",
        "agent": agent,
        "agent_name": AGENT_NAMES[agent],
        "tool": tool,
        "params": params,
        "data": data,
        "answer": answer
    }


def ask(question, filename=None):

    route = route_question(question, filename)

    if route["agent"] == "unsupported":

        return {
            "status": "unsupported",
            "mode": "local",
            "agent": None,
            "tool": None,
            "data": None,
            "answer": (
                "This question is not supported by the "
                "current local router. Try one of these:\n\n"
                + "\n".join("- " + item for item in EXAMPLES)
            )
        }

    return execute_route(route)


def main():

    print("\nFINPILOTAI UNIFIED ASSISTANT")
    print("=" * 60)
    print("Mode: Local - no external API calls")
    print("Six specialized agents available.")
    print("Type examples for supported questions.")
    print("Type quit to exit.\n")

    while True:

        try:
            question = input("You: ").strip()

            if question.lower() in {"quit", "exit"}:
                break

            if question.lower() == "examples":

                for example in EXAMPLES:
                    print("-", example)

                continue

            if not question:
                continue

            result = ask(question)

            if result["status"] == "executed":
                print("\nAgent:", result["agent_name"])
                print("Tool:", result["tool"])

            print("\n" + result["answer"] + "\n")

        except (EOFError, KeyboardInterrupt):
            break

        except ValueError as exc:
            print("Input error:", str(exc))

        except Exception as exc:
            print("Execution error:", type(exc).__name__)


if __name__ == "__main__":
    main()
