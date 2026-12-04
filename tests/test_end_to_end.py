"""FinPilotAI end-to-end integration evaluation."""

import unittest
from decimal import Decimal
from pathlib import Path

import duckdb
from streamlit.testing.v1 import AppTest


ROOT = Path(__file__).resolve().parents[1]

FINANCIAL_DB = (
    ROOT / "data/database/finpilot_db.duckdb"
)

DOCUMENT_DB = (
    ROOT / "data/database/finpilot_rag.duckdb"
)


def money(value):

    amount = Decimal(str(value))

    if amount < 0:
        return f"-${abs(amount):,.2f}"

    return f"${amount:,.2f}"


class EndToEndTests(unittest.TestCase):

    def launch_app(self):

        app = AppTest.from_file(
            str(ROOT / "app.py"),
            default_timeout=30
        ).run()

        self.assertFalse(
            app.exception,
            [item.value for item in app.exception]
        )

        return app

    def test_all_dashboard_pages(self):

        app = self.launch_app()

        pages = app.sidebar.radio[0].options

        self.assertEqual(len(pages), 9)

        self.assertTrue({
            "Subscriptions",
            "Risk Analysis",
            "Investments",
            "Documents",
            "Reports"
        }.issubset(set(pages)))

        for page in pages:

            with self.subTest(page=page):

                app.sidebar.radio[0].set_value(
                    page
                ).run()

                self.assertFalse(
                    app.exception,
                    [item.value for item in app.exception]
                )

                self.assertFalse(
                    app.error,
                    [item.value for item in app.error]
                )

                print("PASS: Dashboard navigation:", page)

    def test_financial_database_integrity(self):

        self.assertTrue(FINANCIAL_DB.is_file())

        conn = duckdb.connect(
            str(FINANCIAL_DB),
            read_only=True
        )

        try:

            tables = conn.execute("""
                SELECT COUNT(*)
                FROM information_schema.tables
                WHERE table_type = 'BASE TABLE'
            """).fetchone()[0]

            self.assertEqual(tables, 11)

            expected = {
                "RAW.PERSONAL_TRANSACTIONS": 806,
                "BUDGET_CASHFLOW.SYNTHETIC_BUDGETS": 72,
                "BUDGET_CASHFLOW.SYNTHETIC_CASHFLOW": 12,
                "INVESTMENTS.INVESTMENT_TRADES": 23,
                "INVESTMENTS.PORTFOLIO_HOLDINGS": 8,
                "MARKET.HISTORICAL_STOCK_PRICES": 192
            }

            for table, expected_count in expected.items():

                count = conn.execute(
                    f"SELECT COUNT(*) FROM {table}"
                ).fetchone()[0]

                self.assertEqual(
                    count,
                    expected_count,
                    table
                )

                print("PASS:", table, count)

        finally:

            conn.close()

    def test_document_database_integrity(self):

        self.assertTrue(DOCUMENT_DB.is_file())

        conn = duckdb.connect(
            str(DOCUMENT_DB),
            read_only=True
        )

        try:

            expected = {
                "RAG.DOCUMENTS": 4,
                "RAG.DOCUMENT_PAGES": 28,
                "RAG.DOCUMENT_CHUNKS": 68
            }

            for table, expected_count in expected.items():

                count = conn.execute(
                    f"SELECT COUNT(*) FROM {table}"
                ).fetchone()[0]

                self.assertEqual(
                    count,
                    expected_count
                )

            orphan_pages = conn.execute("""
                SELECT COUNT(*)
                FROM RAG.DOCUMENT_PAGES p
                LEFT JOIN RAG.DOCUMENTS d
                    ON p.document_id = d.document_id
                WHERE d.document_id IS NULL
            """).fetchone()[0]

            orphan_chunks = conn.execute("""
                SELECT COUNT(*)
                FROM RAG.DOCUMENT_CHUNKS c
                LEFT JOIN RAG.DOCUMENT_PAGES p
                    ON c.page_id = p.page_id
                WHERE p.page_id IS NULL
            """).fetchone()[0]

            searchable = conn.execute("""
                SELECT COUNT(DISTINCT page_id)
                FROM RAG.DOCUMENT_CHUNKS
            """).fetchone()[0]

            self.assertEqual(orphan_pages, 0)
            self.assertEqual(orphan_chunks, 0)
            self.assertEqual(searchable, 25)

            print("PASS: Document index integrity")

        finally:

            conn.close()

    def test_cross_dashboard_financial_consistency(self):

        for month in ["2019-07", "2019-06"]:

            with self.subTest(month=month):

                conn = duckdb.connect(
                    str(FINANCIAL_DB),
                    read_only=True
                )

                try:

                    row = conn.execute("""
                        SELECT
                            ROUND(SUM(CASE
                                WHEN SIGNED_AMOUNT > 0
                                THEN SIGNED_AMOUNT
                                ELSE 0 END), 2),

                            ROUND(SUM(CASE
                                WHEN SIGNED_AMOUNT < 0
                                THEN -SIGNED_AMOUNT
                                ELSE 0 END), 2),

                            ROUND(SUM(SIGNED_AMOUNT), 2)

                        FROM RAW.PERSONAL_TRANSACTIONS

                        WHERE YEAR_MONTH = ?
                        AND COALESCE(
                            IS_TRANSFER_CANDIDATE,
                            FALSE
                        ) = FALSE
                    """, [month]).fetchone()

                finally:

                    conn.close()

                expected = {
                    "Monthly Income": money(row[0]),
                    "Monthly Expenses": money(row[1]),
                    "Net Cash Flow": money(row[2])
                }

                app = self.launch_app()

                app.sidebar.radio[0].set_value(
                    "Risk Analysis"
                ).run()

                app.selectbox(
                    key="risk_month"
                ).set_value(month).run()

                self.assertFalse(app.exception)

                risk_metrics = {
                    item.label: item.value
                    for item in app.metric
                }

                app.sidebar.radio[0].set_value(
                    "Reports"
                ).run()

                app.selectbox(
                    key="report_month"
                ).set_value(month).run()

                app.button(
                    key="generate_report"
                ).click().run()

                self.assertFalse(app.exception)

                self.assertFalse(
                    app.error,
                    [item.value for item in app.error]
                )

                report = app.session_state[
                    "financial_report"
                ]

                for label, value in expected.items():

                    self.assertEqual(
                        risk_metrics[label],
                        value
                    )

                    self.assertEqual(
                        report["summary"][label],
                        value
                    )

                print(
                    "PASS: Cross-dashboard reconciliation:",
                    month
                )


if __name__ == "__main__":
    unittest.main()
