# Legacy Snowflake Implementation

## Purpose

This directory preserves the original Snowflake-based
database implementation of FinPilotAI for academic
documentation and historical reference.

## Original Architecture

FinPilotAI initially used Snowflake as its cloud-based
financial data warehouse, with a Kimball dimensional
model for financial analytics.

## Reason for Migration

The project migrated from Snowflake to DuckDB to:

- Reduce cloud database dependencies and costs.
- Improve accessibility for both team members.
- Support local development.
- Enable reproducible database setup.
- Maintain accurate financial analytics.

## Migration Results

- 5 database schemas.
- 11 database tables.
- 806 personal finance transactions.
- 3 existing AI agents migrated.
- 7 analytics pipelines migrated.
- 36 database validation checks passed.
- All 11 tables successfully reproduced from source data.

## Current Implementation

DuckDB is the active database used by FinPilotAI.

The files in this directory are retained for historical
reference and are not required to run the current system.

The archived files are not maintained or tested as part
of the current implementation.

Do not store credentials or API keys in this directory.
