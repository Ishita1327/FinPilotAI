import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(
    0,
    str(ROOT / "src" / "orchestration")
)

from orchestrator import (
    ask,
    route_question,
    execute_route,
    make_route
)


class OrchestratorTests(unittest.TestCase):

    def test_routing(self):

        cases = [
            (
                "How much did I spend in July 2019?",
                "expense", "monthly_summary"
            ),
            (
                "Show category spending for July 2019",
                "expense", "category_spending"
            ),
            (
                "Show my largest expenses in June 2019",
                "expense", "largest_expenses"
            ),
            (
                "Did I exceed my grocery budget in July 2019?",
                "budget", "budget_status"
            ),
            (
                "Show my budget overview for July 2019",
                "budget", "budget_overview"
            ),
            (
                "Suggest a grocery budget for August 2019",
                "budget", "suggest_budget"
            ),
            (
                "Show my subscriptions",
                "subscription", "subscription_candidates"
            ),
            (
                "Show Netflix payment history",
                "subscription", "merchant_history"
            ),
            (
                "Show financial health for July 2019",
                "risk", "monthly_health"
            ),
            (
                "Which months had unusually high spending?",
                "risk", "spending_anomalies"
            ),
            (
                "Show budget risk for July 2019",
                "risk", "budget_risk"
            ),
            (
                "What was my portfolio worth in December 2025?",
                "investment", "portfolio_summary"
            ),
            (
                "Show portfolio allocation for December 2025",
                "investment", "portfolio_allocation"
            ),
            (
                "Show AAPL stock performance from "
                "December 2025 to October 2026",
                "investment", "stock_performance"
            ),
            (
                "Search documents for payment due date",
                "document", "search"
            )
        ]

        for question, agent, tool in cases:

            with self.subTest(question=question):

                route = route_question(question)

                self.assertEqual(route["agent"], agent)
                self.assertEqual(route["tool"], tool)

    def test_parameter_extraction(self):

        route = route_question(
            "Did I exceed my grocery budget in July 2019?"
        )

        self.assertEqual(
            route["params"],
            {"category": "grocery", "month": "2019-07"}
        )

        route = route_question(
            "Show aapl stock performance from "
            "2025-12 to Oct 2026"
        )

        self.assertEqual(
            route["params"],
            {
                "ticker": "AAPL",
                "start_month": "2025-12",
                "end_month": "2026-10"
            }
        )

    def test_unsupported_questions(self):

        questions = [
            "Who won the World Cup?",
            "What is Tesla worth right now?",
            "Which stock should I buy tomorrow?",
            "How much did I spend?",
            "Predict my future income",
            "Delete all database tables"
        ]

        for question in questions:

            with self.subTest(question=question):

                result = ask(question)

                self.assertEqual(
                    result["status"],
                    "unsupported"
                )

    def test_invalid_inputs(self):

        for question in [
            "",
            " ",
            "Show expenses for 2019-13"
        ]:

            with self.subTest(question=question):

                with self.assertRaises(ValueError):
                    route_question(question)

    def test_route_validation(self):

        routes = [
            make_route("unknown", "unknown"),
            make_route("expense", "delete_table"),
            make_route("expense", "monthly_summary"),
            make_route(
                "expense",
                "monthly_summary",
                month="2019-07",
                sql="DROP TABLE transactions"
            ),
            make_route(
                "investment",
                "portfolio_summary",
                month="2025-99"
            )
        ]

        for route in routes:

            with self.subTest(route=route):

                with self.assertRaises(ValueError):
                    execute_route(route)

    def test_all_six_agents_without_api(self):

        cases = [
            (
                "How much did I spend in July 2019?",
                "expense"
            ),
            (
                "Suggest a grocery budget for August 2019",
                "budget"
            ),
            (
                "Show my subscriptions",
                "subscription"
            ),
            (
                "Show financial health for July 2019",
                "risk"
            ),
            (
                "What was my portfolio worth in December 2025?",
                "investment"
            ),
            (
                "Search documents for payment due date",
                "document"
            )
        ]

        with patch(
            "google.genai.Client",
            side_effect=AssertionError(
                "External API calls are prohibited"
            )
        ) as mocked_client:

            for question, agent in cases:

                with self.subTest(question=question):

                    result = ask(question)

                    self.assertEqual(
                        result["status"], "executed"
                    )

                    self.assertEqual(result["agent"], agent)
                    self.assertEqual(result["mode"], "local")
                    self.assertTrue(result["data"])
                    self.assertTrue(result["answer"])

            mocked_client.assert_not_called()

    def test_known_financial_results(self):

        risk = ask(
            "Show financial health for July 2019"
        )

        self.assertIn("$1,948.88", risk["answer"])

        investment = ask(
            "What was my portfolio worth in December 2025?"
        )

        self.assertIn("$17,198.47", investment["answer"])

    def test_document_filter(self):

        result = ask(
            "Payment",
            filename="Credit_Card_Statement.pdf"
        )

        self.assertEqual(result["agent"], "document")

        self.assertEqual(
            result["data"]["status"],
            "local_only"
        )

        self.assertTrue(result["data"]["matches"])

        for item in result["data"]["matches"]:

            self.assertEqual(
                item["filename"],
                "Credit_Card_Statement.pdf"
            )

    def test_document_no_matches(self):

        result = ask(
            "Search documents for zxqvnonexistentterm98765"
        )

        self.assertEqual(
            result["data"]["status"],
            "no_matches"
        )


if __name__ == "__main__":
    unittest.main()
