"""Document dashboard integration tests."""

import unittest

from streamlit.testing.v1 import AppTest


class DocumentDashboardTests(unittest.TestCase):

    def setUp(self):

        self.app = AppTest.from_file(
            "app.py",
            default_timeout=30
        ).run()

        self.assertFalse(self.app.exception)

        self.app.sidebar.radio[0].set_value(
            "Documents"
        ).run()

        self.assertFalse(self.app.exception)
        self.assertFalse(self.app.error)

    def metrics(self):

        return {
            item.label: item.value
            for item in self.app.metric
        }

    def test_document_statistics(self):

        metrics = self.metrics()

        expected = {
            "Indexed Documents": "4",
            "Total Pages": "28",
            "Searchable Pages": "25",
            "Searchable Chunks": "68"
        }

        for label, value in expected.items():

            self.assertEqual(
                metrics[label],
                value
            )

    def test_extraction_quality(self):

        metrics = self.metrics()

        self.assertEqual(
            metrics["Searchable Coverage"],
            "89.29%"
        )

        self.assertEqual(
            metrics["Pages Requiring Review"],
            "3"
        )

    def test_filtered_document_search(self):

        self.app.selectbox(
            key="document_filter"
        ).set_value(
            "Credit_Card_Statement.pdf"
        ).run()

        self.app.text_input(
            key="document_query"
        ).set_value("Payment")

        self.app.button(
            key="document_search"
        ).click().run()

        self.assertFalse(self.app.exception)
        self.assertFalse(self.app.error)

        saved = self.app.session_state[
            "document_result"
        ]

        result = saved["result"]

        self.assertEqual(
            result["agent"],
            "document"
        )

        matches = result["data"]["matches"]

        self.assertTrue(matches)

        for item in matches:

            self.assertEqual(
                item["filename"],
                "Credit_Card_Statement.pdf"
            )

    def test_document_no_matches(self):

        self.app.text_input(
            key="document_query"
        ).set_value(
            "zxqvnonexistentterm98765"
        )

        self.app.button(
            key="document_search"
        ).click().run()

        self.assertFalse(self.app.exception)
        self.assertFalse(self.app.error)

        result = self.app.session_state[
            "document_result"
        ]["result"]

        self.assertEqual(
            result["data"]["status"],
            "no_matches"
        )

        self.assertTrue(
            any(
                "No matching document evidence"
                in item.value
                for item in self.app.info
            )
        )


if __name__ == "__main__":
    unittest.main()
