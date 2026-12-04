"""Subscription dashboard integration tests."""

import unittest

from streamlit.testing.v1 import AppTest


class SubscriptionDashboardTests(unittest.TestCase):

    def setUp(self):

        self.app = AppTest.from_file(
            "app.py",
            default_timeout=30
        ).run()

        self.assertFalse(self.app.exception)
        self.assertFalse(self.app.error)

        self.app.sidebar.radio[0].set_value(
            "Subscriptions"
        ).run()

        self.assertFalse(self.app.exception)
        self.assertFalse(self.app.error)

    def metrics(self):

        return {
            item.label: item.value
            for item in self.app.metric
        }

    def test_monthly_spending(self):

        metrics = self.metrics()

        self.assertEqual(
            metrics["Monthly Spending"],
            "$24.59"
        )

        self.assertEqual(
            metrics["Recurring Payments"],
            "2"
        )

        self.assertEqual(
            metrics["Unique Merchants"],
            "2"
        )

    def test_historical_spending(self):

        self.assertEqual(
            self.metrics()[
                "Total Historical Subscription Spending"
            ],
            "$470.39"
        )

    def test_merchant_selection(self):

        for merchant, expected in [
            ("Netflix", "$245.90"),
            ("Spotify", "$224.49")
        ]:

            with self.subTest(merchant=merchant):

                self.app.selectbox(
                    key="subscription_merchant"
                ).set_value(merchant).run()

                self.assertFalse(self.app.exception)
                self.assertFalse(self.app.error)

                self.assertEqual(
                    self.metrics()[
                        "Historical Merchant Spending"
                    ],
                    expected
                )

    def test_month_selection(self):

        self.app.selectbox(
            key="subscription_month"
        ).set_value("2019-06").run()

        self.assertFalse(self.app.exception)
        self.assertFalse(self.app.error)


if __name__ == "__main__":
    unittest.main()
