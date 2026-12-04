"""Investment dashboard integration tests."""

import unittest

from streamlit.testing.v1 import AppTest


class InvestmentDashboardTests(unittest.TestCase):

    def setUp(self):

        self.app = AppTest.from_file(
            "app.py",
            default_timeout=30
        ).run()

        self.assertFalse(self.app.exception)
        self.assertFalse(self.app.error)

        self.app.sidebar.radio[0].set_value(
            "Investments"
        ).run()

        self.assertFalse(self.app.exception)
        self.assertFalse(self.app.error)

    def metrics(self):

        return {
            item.label: item.value
            for item in self.app.metric
        }

    def test_december_portfolio_valuation(self):

        metrics = self.metrics()

        expected = {
            "Total Cost Basis": "$12,882.68",
            "Portfolio Value": "$17,198.47",
            "Unrealized Gain / Loss": "$4,315.79",
            "Gain Percentage": "33.50%"
        }

        for label, value in expected.items():

            self.assertEqual(
                metrics[label],
                value
            )

    def test_october_hypothetical_valuation(self):

        self.app.selectbox(
            key="investment_month"
        ).set_value("2026-10").run()

        self.assertFalse(self.app.exception)
        self.assertFalse(self.app.error)

        self.assertEqual(
            self.metrics()["Portfolio Value"],
            "$18,443.66"
        )

        self.assertTrue(
            any(
                "Hypothetical valuation" in item.value
                for item in self.app.warning
            )
        )

    def test_apple_stock_performance(self):

        self.app.selectbox(
            key="investment_ticker"
        ).set_value("AAPL").run()

        self.assertFalse(self.app.exception)
        self.assertFalse(self.app.error)

        self.assertEqual(
            self.metrics()["Historical Price Return"],
            "23.83%"
        )

    def test_investment_tabs(self):

        labels = {
            tab.label for tab in self.app.tabs
        }

        self.assertTrue({
            "Portfolio Allocation",
            "Concentration Risk",
            "Stock Performance",
            "Trade History"
        }.issubset(labels))


if __name__ == "__main__":
    unittest.main()
