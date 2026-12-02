from pathlib import Path
from datetime import datetime
from decimal import Decimal
import csv
import duckdb

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = (
    PROJECT_ROOT / "data" / "database" / "finpilot_db.duckdb"
)

MARKET_DATA = (
    PROJECT_ROOT / "data" / "raw" / "historical_market"
)

COMPANIES = {
    "AMC Entertainment Holdings": "AMC",
    "Apple": "AAPL",
    "Berkshire Hathaway B": "BRK.B",
    "BlackRock": "BLK",
    "JPMorgan": "JPM",
    "Microsoft": "MSFT",
    "NVIDIA": "NVDA",
    "Tesla": "TSLA"
}


def clean_number(value):
    return Decimal(value.replace(",", "").strip())


def clean_volume(value):

    value = value.strip().upper().replace(",", "")

    if value in ("", "-", "N/A"):
        return None

    multipliers = {
        "K": 1000,
        "M": 1000000,
        "B": 1000000000,
        "T": 1000000000000
    }

    if value[-1] in multipliers:
        return int(
            Decimal(value[:-1]) * multipliers[value[-1]]
        )

    return int(Decimal(value))


def clean_percentage(value):

    value = value.strip().replace("%", "")

    if value in ("", "-", "N/A"):
        return None

    return Decimal(value)


def import_market_data():

    if not DATABASE_PATH.exists():
        raise FileNotFoundError(
            "Run setup_duckdb.py first."
        )

    records = []

    for company, ticker in COMPANIES.items():

        path = MARKET_DATA / (
            f"{company} Stock Price History.csv"
        )

        count = 0

        with path.open(
            encoding="utf-8-sig",
            newline=""
        ) as file:

            reader = csv.DictReader(file)

            for row in reader:

                price_date = datetime.strptime(
                    row["Date"], "%m/%d/%Y"
                ).date()

                records.append((
                    ticker,
                    company,
                    price_date,
                    clean_number(row["Price"]),
                    clean_number(row["Open"]),
                    clean_number(row["High"]),
                    clean_number(row["Low"]),
                    clean_volume(row["Vol."]),
                    clean_percentage(row["Change %"])
                ))

                count += 1

        print(f"{ticker}: {count} records")

    if not records:
        raise ValueError("No market records found")

    conn = duckdb.connect(str(DATABASE_PATH))

    try:

        conn.execute("BEGIN TRANSACTION")

        conn.execute("""
            CREATE SCHEMA IF NOT EXISTS MARKET
        """)

        conn.execute("""
            CREATE OR REPLACE TABLE
            MARKET.HISTORICAL_STOCK_PRICES (
                ticker VARCHAR NOT NULL,
                company_name VARCHAR NOT NULL,
                price_date DATE NOT NULL,
                close_price DECIMAL(18, 6),
                open_price DECIMAL(18, 6),
                high_price DECIMAL(18, 6),
                low_price DECIMAL(18, 6),
                volume BIGINT,
                change_percent DECIMAL(12, 4),
                PRIMARY KEY (ticker, price_date)
            )
        """)

        conn.executemany("""
            INSERT INTO MARKET.HISTORICAL_STOCK_PRICES
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, records)

        count = conn.execute("""
            SELECT COUNT(*)
            FROM MARKET.HISTORICAL_STOCK_PRICES
        """).fetchone()[0]

        if count != len(records):
            raise ValueError("Market record count mismatch")

        conn.execute("COMMIT")

        print("\nHistorical market data imported successfully")
        print("Total stock price records:", count)

    except Exception:
        conn.execute("ROLLBACK")
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    import_market_data()
