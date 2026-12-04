from duckdb_connection import get_duckdb_connection

print("Connecting to DuckDB...")

conn = get_duckdb_connection()

try:
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            TRANSACTION_DATE,
            DESCRIPTION,
            AMOUNT,
            CATEGORY,
            TRANSACTION_TYPE
        FROM RAW.PERSONAL_TRANSACTIONS
        ORDER BY TRANSACTION_DATE DESC
        LIMIT 10
    """)

    print("\nLatest 10 transactions:\n")

    for row in cursor.fetchall():
        print(row)

    cursor.close()

finally:
    conn.close()
    print("\nConnection closed.")