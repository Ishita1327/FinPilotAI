from setup_duckdb import setup_database
from import_financial_datasets import import_financial_datasets
from import_market_data import import_market_data


def setup_all_databases():

    print("\n" + "=" * 60)
    print("FINPILOTAI - COMPLETE DATABASE SETUP")
    print("=" * 60)

    print("\nSTEP 1: Personal finance database")
    setup_database()

    print("\nSTEP 2: Budget, cashflow and investments")
    import_financial_datasets()

    print("\nSTEP 3: Historical market data")
    import_market_data()

    print("\n" + "=" * 60)
    print("FINPILOTAI DATABASE SETUP COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    setup_all_databases()
