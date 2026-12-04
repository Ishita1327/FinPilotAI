"""Financial report generation and export tests."""

import csv
import io
import json
import unittest

from pypdf import PdfReader
from streamlit.testing.v1 import AppTest


class ReportDashboardTests(unittest.TestCase):

    def setUp(self):

        self.app = AppTest.from_file(
            "app.py",
            default_timeout=30
        ).run()

        self.assertFalse(self.app.exception)

        self.app.sidebar.radio[0].set_value(
            "Reports"
        ).run()

        self.assertFalse(self.app.exception)

    def generate(self, month="2019-07"):

        self.app.selectbox(
            key="report_month"
        ).set_value(month).run()

        self.app.button(
            key="generate_report"
        ).click().run()

        self.assertFalse(self.app.exception)
        self.assertFalse(
            self.app.error,
            [error.value for error in self.app.error]
        )

        return self.app.session_state[
            "financial_report"
        ]

    def test_july_report(self):

        report = self.generate()

        self.assertEqual(
            report["period"],
            "2019-07"
        )

        self.assertEqual(
            report["summary"]["Monthly Income"],
            "$4,500.00"
        )

        self.assertEqual(
            report["summary"]["Monthly Expenses"],
            "$2,551.12"
        )

        self.assertEqual(
            report["summary"]["Net Cash Flow"],
            "$1,948.88"
        )

        self.assertEqual(
            report["summary"]["Savings Rate"],
            "43.31%"
        )

    def test_june_report(self):

        report = self.generate("2019-06")

        self.assertEqual(
            report["summary"]["Net Cash Flow"],
            "-$6,912.38"
        )

        self.assertEqual(
            report["summary"]["Savings Rate"],
            "-172.81%"
        )

    def test_multi_agent_sections(self):

        report = self.generate()

        sections = report["sections"]

        self.assertEqual(len(sections), 5)

        agents = {
            result["agent"]
            for result in sections.values()
        }

        self.assertEqual(
            agents,
            {
                "expense",
                "budget",
                "subscription",
                "risk"
            }
        )

        for result in sections.values():

            self.assertNotIn(
                result.get("status"),
                {"error", "unsupported"}
            )

            self.assertTrue(result["answer"])

    def test_report_exports(self):

        report = self.generate()

        from src.ui.report_page import (
            report_to_csv,
            report_to_json,
            report_to_pdf
        )

        csv_data = report_to_csv(
            report
        ).decode("utf-8")

        records = list(
            csv.DictReader(
                io.StringIO(csv_data)
            )
        )

        self.assertEqual(len(records), 5)

        json_data = json.loads(
            report_to_json(report)
        )

        self.assertEqual(
            json_data["period"],
            "2019-07"
        )

        pdf_data = report_to_pdf(report)

        self.assertTrue(
            pdf_data.startswith(b"%PDF")
        )

        reader = PdfReader(
            io.BytesIO(pdf_data)
        )

        self.assertGreater(
            len(reader.pages), 0
        )

        text = "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

        for expected in [
            "FINPILOTAI",
            "2019-07",
            "$1,948.88",
            "43.31%"
        ]:

            self.assertIn(expected, text)


if __name__ == "__main__":
    unittest.main()
