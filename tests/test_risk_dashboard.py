"""Financial risk dashboard integration tests."""

import unittest

from streamlit.testing.v1 import AppTest


class RiskDashboardTests(unittest.TestCase):

    def setUp(self):

        self.app = AppTest.from_file(
            "app.py",
            default_timeout=30
        ).run()

        self.assertFalse(self.app.exception)
        self.assertFalse(self.app.error)

        self.app.sidebar.radio[0].set_value(
            "Risk Analysis"
        ).run()

        self.assertFalse(self.app.exception)

    def metrics(self):

        return {
            item.label: item.value
            for item in self.app.metric
        }

    def test_july_financial_health(self):

        metrics = self.metrics()

        self.assertEqual(
            metrics["Monthly Income"],
            "$4,500.00"
        )

        self.assertEqual(
            metrics["Monthly Expenses"],
            "$2,551.12"
        )

        self.assertEqual(
            metrics["Net Cash Flow"],
            "$1,948.88"
        )

        self.assertEqual(
            metrics["Savings Rate"],
            "43.31%"
        )

    def test_june_cash_flow_deficit(self):

        self.app.selectbox(
            key="risk_month"
        ).set_value("2019-06").run()

        self.assertFalse(self.app.exception)

        metrics = self.metrics()

        self.assertEqual(
            metrics["Net Cash Flow"],
            "-$6,912.38"
        )

        self.assertEqual(
            metrics["Savings Rate"],
            "-172.81%"
        )

        self.assertTrue(
            any(
                "Cash flow deficit detected" in item.value
                for item in self.app.error
            )
        )

    def test_high_spending_detection(self):

        self.app.selectbox(
            key="risk_month"
        ).set_value("2019-06").run()

        self.assertFalse(self.app.exception)

        self.assertTrue(
            any(
                "Unusually high historical spending"
                in item.value
                for item in self.app.warning
            )
        )

        self.assertEqual(
            self.metrics()["Largest Expense"],
            "$9,200.00"
        )

    def test_risk_analysis_tabs(self):

        labels = {
            tab.label for tab in self.app.tabs
        }

        self.assertTrue({
            "Cash Flow Deficits",
            "Spending Anomalies",
            "Budget Risk"
        }.issubset(labels))


if __name__ == "__main__":
    unittest.main()
