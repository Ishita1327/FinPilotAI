from pathlib import Path
import duckdb

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_DIR = PROJECT_ROOT / "data" / "database"
DATABASE_PATH = DATABASE_DIR / "finpilot_db.duckdb"

TRANSACTIONS_CSV = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "personal_transactions_cleaned.csv"
)


def setup_database():

    if not TRANSACTIONS_CSV.exists():
        raise FileNotFoundError(
            f"Dataset not found: {TRANSACTIONS_CSV}"
        )

    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    conn = duckdb.connect(str(DATABASE_PATH))

    try:
        conn.execute("BEGIN TRANSACTION")

        conn.execute("CREATE SCHEMA IF NOT EXISTS RAW")
        conn.execute("CREATE SCHEMA IF NOT EXISTS ANALYTICS")

        conn.execute("""
            CREATE OR REPLACE TABLE RAW.PERSONAL_TRANSACTIONS AS
            SELECT
                CAST(transaction_date AS DATE) AS transaction_date,
                CAST(description AS VARCHAR) AS description,
                CAST(amount AS DECIMAL(18, 2)) AS amount,
                CAST(transaction_type AS VARCHAR) AS transaction_type,
                CAST(category AS VARCHAR) AS category,
                CAST(account_name AS VARCHAR) AS account_name,
                CAST(source_month AS VARCHAR) AS source_month,
                CAST(is_transfer_candidate AS BOOLEAN) AS is_transfer_candidate,
                CAST(is_subscription_candidate AS BOOLEAN) AS is_subscription_candidate,
                CAST(signed_amount AS DECIMAL(18, 2)) AS signed_amount,
                CAST(year_month AS VARCHAR) AS year_month
            FROM read_csv_auto(?, header=true, all_varchar=true)
        """, [str(TRANSACTIONS_CSV)])

        count = conn.execute("""
            SELECT COUNT(*)
            FROM RAW.PERSONAL_TRANSACTIONS
        """).fetchone()[0]

        model_path = (
            PROJECT_ROOT
            / "sql"
            / "finpilot_duckdb_model.sql"
        )

        conn.execute(model_path.read_text())

        fact_count = conn.execute("""
            SELECT COUNT(*)
            FROM ANALYTICS.FACT_TRANSACTIONS
        """).fetchone()[0]

        if count != fact_count:
            raise ValueError("RAW and FACT counts do not match")

        conn.execute("COMMIT")

        print("Kimball model created successfully")
        print("Fact transactions:", fact_count)

        print("=" * 50)
        print("FinPilotAI DuckDB setup successful")
        print("=" * 50)
        print("Database:", DATABASE_PATH)
        print("Schemas: RAW, ANALYTICS")
        print("Table: RAW.PERSONAL_TRANSACTIONS")
        print("Total transactions:", count)

    except Exception:
        conn.execute("ROLLBACK")
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    setup_database()
