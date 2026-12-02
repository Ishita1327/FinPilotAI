from pathlib import Path
import duckdb

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = (
    PROJECT_ROOT / "data" / "database" / "finpilot_db.duckdb"
)

RAW_DATA = PROJECT_ROOT / "data" / "raw"


def import_financial_datasets():

    if not DATABASE_PATH.exists():
        raise FileNotFoundError(
            "Run setup_duckdb.py first."
        )

    datasets = [
        (
            "BUDGET_CASHFLOW",
            "SYNTHETIC_BUDGETS",
            "budget_cashflow/synthetic_budgets.csv"
        ),
        (
            "BUDGET_CASHFLOW",
            "SYNTHETIC_CASHFLOW",
            "budget_cashflow/synthetic_cashflow.csv"
        ),
        (
            "INVESTMENTS",
            "INVESTMENT_TRADES",
            "investments/synthetic_investment_trades.csv"
        ),
        (
            "INVESTMENTS",
            "PORTFOLIO_HOLDINGS",
            "investments/synthetic_portfolio_holdings.csv"
        )
    ]

    conn = duckdb.connect(str(DATABASE_PATH))

    try:
        conn.execute("BEGIN TRANSACTION")

        for schema, table, filename in datasets:

            csv_path = RAW_DATA / filename

            if not csv_path.exists():
                raise FileNotFoundError(csv_path)

            conn.execute(
                f"CREATE SCHEMA IF NOT EXISTS {schema}"
            )

            conn.execute(f"""
                CREATE OR REPLACE TABLE {schema}.{table} AS
                SELECT *
                FROM read_csv_auto(?, header=true)
            """, [str(csv_path)])

            count = conn.execute(f"""
                SELECT COUNT(*)
                FROM {schema}.{table}
            """).fetchone()[0]

            print(f"{schema}.{table}: {count} rows")

        decimal_columns = {
            "BUDGET_CASHFLOW.SYNTHETIC_BUDGETS": {
                "budget_amount": 2,
                "actual_amount": 2,
                "remaining_budget": 2
            },
            "BUDGET_CASHFLOW.SYNTHETIC_CASHFLOW": {
                "total_income": 2,
                "total_expenses": 2,
                "net_cash_flow": 2
            },
            "INVESTMENTS.INVESTMENT_TRADES": {
                "price_per_share": 6,
                "gross_amount": 2,
                "fee": 2,
                "cash_amount_abs": 2
            },
            "INVESTMENTS.PORTFOLIO_HOLDINGS": {
                "total_cost_basis": 2,
                "average_cost_per_share": 6
            }
        }

        for table, columns in decimal_columns.items():
            for column, scale in columns.items():
                conn.execute(f"""
                    ALTER TABLE {table}
                    ALTER COLUMN {column}
                    SET DATA TYPE DECIMAL(18, {scale})
                """)

        print("Financial decimal types configured")

        conn.execute("COMMIT")

        print("\nFinancial datasets imported successfully")

    except Exception:
        conn.execute("ROLLBACK")
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    import_financial_datasets()
