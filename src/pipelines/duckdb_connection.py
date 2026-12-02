from pathlib import Path
import duckdb

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = (
    PROJECT_ROOT
    / "data"
    / "database"
    / "finpilot_db.duckdb"
)


def get_duckdb_connection():

    if not DATABASE_PATH.exists():
        raise FileNotFoundError(
            "DuckDB database not found. "
            "Run python src/pipelines/setup_duckdb.py first."
        )

    return duckdb.connect(
        str(DATABASE_PATH),
        read_only=True
    )
