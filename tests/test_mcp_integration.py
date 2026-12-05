"""End-to-end MCP tests for Financial Pulse."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MCP_PYTHON = ROOT / ".venv-mcp" / "bin" / "python"


@unittest.skipUnless(
    MCP_PYTHON.is_file(),
    "Optional MCP environment is not installed."
)
class MCPIntegrationTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.results = {}

        for month in ["2019-05", "2019-06", "2019-07"]:
            process = subprocess.run(
                [
                    str(MCP_PYTHON),
                    "-m",
                    "src.integrations.mcp_client",
                    month
                ],
                cwd=str(ROOT),
                capture_output=True,
                text=True,
                timeout=60,
                check=True
            )

            cls.results[month] = json.loads(process.stdout)

    def test_mcp_connection(self):
        result = self.results["2019-07"]

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["transport"], "stdio")
        self.assertTrue(result["protocol_version"])

    def test_mcp_tool_discovery(self):
        result = self.results["2019-07"]

        self.assertIn(
            "monthly_expense_summary",
            result["discovered_tools"]
        )

        self.assertEqual(
            result["executed_tool"],
            "monthly_expense_summary"
        )

    def test_july_positive_cash_flow(self):
        data = self.results["2019-07"]["data"]

        self.assertAlmostEqual(data["income"], 4500.00)
        self.assertAlmostEqual(data["expenses"], 2551.12)
        self.assertAlmostEqual(data["net_cash_flow"], 1948.88)
        self.assertAlmostEqual(data["savings_rate"], 43.31)

    def test_june_cash_flow_deficit(self):
        data = self.results["2019-06"]["data"]

        self.assertAlmostEqual(data["income"], 4000.00)
        self.assertAlmostEqual(data["expenses"], 10912.38)
        self.assertAlmostEqual(data["net_cash_flow"], -6912.38)
        self.assertAlmostEqual(data["savings_rate"], -172.81)

    def test_may_financial_snapshot(self):
        data = self.results["2019-05"]["data"]

        self.assertAlmostEqual(data["income"], 4000.00)
        self.assertAlmostEqual(data["expenses"], 2253.41)
        self.assertAlmostEqual(data["net_cash_flow"], 1746.59)
        self.assertAlmostEqual(data["savings_rate"], 43.66)

    def test_spending_intelligence(self):
        insights = self.results["2019-07"]["data"][
            "resilience_insights"
        ]

        self.assertAlmostEqual(
            insights["daily_spending_rate"], 82.29
        )

        self.assertAlmostEqual(
            insights["expense_to_income_ratio"], 56.69
        )

        self.assertAlmostEqual(
            insights["financial_breathing_room"], 1948.88
        )

    def test_monthly_spending_comparison(self):
        insights = self.results["2019-07"]["data"][
            "resilience_insights"
        ]

        self.assertEqual(
            insights["previous_month"], "2019-06"
        )

        self.assertAlmostEqual(
            insights["previous_month_expenses"], 10912.38
        )

        self.assertAlmostEqual(
            insights["monthly_spending_change"], -76.62
        )

    def test_emergency_fund_estimator(self):
        insights = self.results["2019-07"]["data"][
            "resilience_insights"
        ]

        self.assertAlmostEqual(
            insights["emergency_fund_3_months"], 7653.36
        )

        self.assertAlmostEqual(
            insights["emergency_fund_6_months"], 15306.72
        )

    def test_deficit_breathing_room(self):
        insights = self.results["2019-06"]["data"][
            "resilience_insights"
        ]

        self.assertEqual(
            insights["financial_breathing_room"], 0
        )


if __name__ == "__main__":
    unittest.main()
