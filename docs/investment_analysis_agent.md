# FinPilotAI Investment Analysis Agent

## Overview

The Investment Analysis Agent answers historical investment
questions using synthetic investment records and historical
monthly stock prices stored in DuckDB.

## Architecture

User Question
-> Gemini Tool Router
-> Parameter Validation
-> Investment Analytics Engine
-> DuckDB
-> Deterministic Financial Response

Gemini selects approved tools rather than generating SQL.
Python Decimal calculations and deterministic formatting
provide consistent numerical results.

## Implementation Files

- src/agents/investment_analysis_agent.py
- src/pipelines/investment_analytics.py

## Supported Tools

| Tool | Purpose |
|---|---|
| portfolio_summary | Portfolio valuation and unrealized gains |
| holding_performance | Individual stock holding performance |
| portfolio_allocation | Portfolio weights |
| concentration_risk | Individual and top-three concentration |
| stock_performance | Historical monthly price returns |
| trade_history | Recorded investment transactions |

## Database Tables

- INVESTMENTS.INVESTMENT_TRADES: 23 records
- INVESTMENTS.PORTFOLIO_HOLDINGS: 8 records
- MARKET.HISTORICAL_STOCK_PRICES: 192 records

The holdings snapshot is dated December 31, 2025.
Market data covers November 2024 through October 2026.

## Verified Financial Results

| Metric | Result |
|---|---:|
| Portfolio cost basis | $12,882.68 |
| December 2025 estimated value | $17,198.47 |
| Unrealized gain | $4,315.79 |
| Gain relative to cost basis | 33.50% |
| Apple holding gain | $662.96 |
| AMC holding loss | $47.88 |
| Largest holding weight (BLK) | 18.67% |
| Top-three holding weight | 50.67% |
| October 2026 hypothetical value | $18,443.66 |
| Apple historical price return | 23.83% |

## Validation

- Analytics engine: 33/33 checks passed.
- Offline agent integration: 20/20 checks passed.
- Gemini routing regression: 8/8 checks passed.

The routing regression tests verify corrections for
hypothetical historical valuations and missing price data.

## Running the Agent

From the project root with the virtual environment active:

    python src/agents/investment_analysis_agent.py

Example questions:

- What was my portfolio worth in December 2025?
- How did my Apple holding perform in December 2025?
- Show my portfolio allocation for December 2025.
- What was my portfolio concentration risk in December 2025?
- Show my Apple investment trades.

## Limitations

- Historical prices are supplied dataset records, not live quotes.
- Market prices are assumed to be denominated in USD.
- Holdings and investment trades are synthetic.
- Later valuations assume unchanged historical holdings.
- The 25% concentration threshold is illustrative.
- Realized profits, dividends and taxes are not calculated.
- No future predictions or investment recommendations.
- Gemini routing may occasionally misinterpret questions.
- User questions are transmitted to the Gemini API.
- Python 3.9 produces end-of-life dependency warnings.

## Team Compatibility

No additional Python dependencies or database tables
are required.

Each teammate uses an independently recreated local
DuckDB database and their own Gemini API key.
