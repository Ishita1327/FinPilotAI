import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(
    0,
    str(ROOT / "src" / "orchestration")
)

from orchestrator import ask
from answer_formatter import format_rows


class LocalAnswerTests(unittest.TestCase):

    def test_expense_answer(self):

        result = ask(
            "How much did I spend in July 2019?"
        )

        self.assertIn(
            "Expenses: $2,551.12",
            result["answer"]
        )

        self.assertIn(
            "Net cash flow: $1,948.88",
            result["answer"]
        )

    def test_over_budget_format(self):

        answer = format_rows(
            [{
                "category": "Groceries",
                "spent": "330.54",
                "budget": "300.00",
                "remaining": "-30.54",
                "over_budget": True
            }],
            "budget",
            "budget_status"
        )

        self.assertIn(
            "Over budget by: $30.54",
            answer
        )

    def test_under_budget_format(self):

        answer = format_rows(
            [{
                "category": "Restaurants",
                "remaining": "19.36"
            }],
            "budget",
            "budget_status"
        )

        self.assertIn(
            "Remaining budget: $19.36",
            answer
        )

    def test_unconfigured_budget(self):

        answer = format_rows(
            [{
                "category": "Utilities",
                "budget": None,
                "remaining": None
            }],
            "budget",
            "budget_status"
        )

        self.assertIn(
            "Budget: Not available",
            answer
        )

        self.assertNotIn("$0.00", answer)

    def test_subscription_answer(self):

        result = ask("Show my subscriptions")

        self.assertIn("Spotify", result["answer"])
        self.assertIn("Netflix", result["answer"])
        self.assertIn("$224.49", result["answer"])

    def test_empty_results(self):

        answer = format_rows(
            [],
            "expense",
            "monthly_summary"
        )

        self.assertIn(
            "No matching financial records",
            answer
        )

    def test_all_supported_tools(self):

        questions = [
            "How much did I spend in July 2019?",
            "Show category spending for July 2019",
            "Show largest expenses in June 2019",
            "Show high spending months",
            "Did I exceed my grocery budget in July 2019?",
            "Show budget overview for July 2019",
            "Suggest a grocery budget for August 2019",
            "Show my subscriptions",
            "Show subscription spending for July 2019",
            "Show Netflix payment history",
            "Show financial health for July 2019",
            "Show cash flow deficits",
            "Which months had unusually high spending?",
            "Show budget risk for July 2019",
            "What was my portfolio worth in December 2025?",
            "Show AAPL holding performance for December 2025",
            "Show portfolio allocation for December 2025",
            "Show portfolio concentration risk for December 2025",
            "Show AAPL stock performance from December 2025 to October 2026",
            "Show trade history",
            "Search documents for payment due date"
        ]

        with patch(
            "google.genai.Client",
            side_effect=AssertionError(
                "External API calls prohibited"
            )
        ) as client:

            for question in questions:

                with self.subTest(question=question):

                    result = ask(question)

                    self.assertEqual(
                        result["status"],
                        "executed"
                    )

                    self.assertTrue(result["data"])
                    self.assertTrue(result["answer"])

            client.assert_not_called()


if __name__ == "__main__":
    unittest.main()
