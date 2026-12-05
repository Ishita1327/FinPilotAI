# FinPilotAI

### Multi-Agent Personal Finance Intelligence

![Python](https://img.shields.io/badge/Python-3.x-blue)
![DuckDB](https://img.shields.io/badge/DuckDB-1.3.2-yellow)
![Streamlit](https://img.shields.io/badge/Streamlit-1.49.1-red)
![Tests](https://img.shields.io/badge/Tests-40%20Passing-green)
![Mode](https://img.shields.io/badge/Execution-Local-brightgreen)

## Project Overview

FinPilotAI is an academic AI Engineering project that
integrates specialized financial agents, deterministic
SQL analytics, document retrieval and an interactive
Streamlit dashboard.

The system enables users to analyze expenses, budgets,
subscriptions, cash flow, historical investments and
financial documents through a unified interface.

The project emphasizes numerical reliability,
traceable results, modular architecture and
reproducible local execution.

## Project Objectives

- Consolidate fragmented financial information.
- Automate financial analysis through specialized agents.
- Reduce numerical hallucinations using deterministic SQL.
- Provide natural-language financial tool routing.
- Retrieve relevant evidence from financial documents.
- Support reproducible development without paid cloud services.

## Implemented Features

| Component | Function | Status |
|---|---|---|
| Financial Overview | Income, expenses and cash flow | Implemented |
| AI Assistant | Unified natural-language interface | Implemented |
| Expense Analysis | Monthly and category spending | Implemented |
| Budget Planning | Budget utilization and comparisons | Implemented |
| Subscription Analysis | Recurring payment detection | Implemented |
| Financial Risk Analysis | Historical risk indicators | Implemented |
| Investment Analysis | Portfolio and stock analytics | Implemented |
| Document Intelligence | Local PDF retrieval and references | Implemented |
| Financial Reports | PDF, CSV and JSON exports | Implemented |

## System Architecture

FinPilotAI contains six specialized agents and one
central orchestration layer.

The local orchestrator performs rule-based intent routing,
parameter validation and deterministic answer formatting.

```mermaid
flowchart TD
    U[User] --> UI[Streamlit Dashboard]
    UI --> O[Multi-Agent Orchestrator]

    O --> E[Expense Agent]
    O --> B[Budget Agent]
    O --> S[Subscription Agent]
    O --> F[Financial Risk Agent]
    O --> I[Investment Agent]
    O --> R[Document RAG Agent]

    E --> T[Approved Analytical Tools]
    B --> T
    S --> T
    F --> T
    I --> T

    T --> D[(Financial DuckDB)]
    R --> BM[BM25 Retrieval]
    BM --> RD[(Document DuckDB)]

    D --> A[Validated Results]
    RD --> A
    A --> AF[Deterministic Answer Formatter]
    AF --> UI

    CSV[Financial CSV Datasets] --> P[Setup Pipelines]
    P --> D
    PDF[Sample Financial PDFs] --> RP[Extraction and Chunking]
    RP --> RD
```

## Specialized Agents

| Agent | Supported Capabilities |
|---|---|
| Expense Analysis | Monthly summaries, category spending, high spending months, largest expenses |
| Budget Planning | Budget status, budget overview, budget suggestions |
| Subscription Analysis | Subscription candidates, spending, merchant history |
| Financial Insights and Risk | Monthly health, budget risk, cash flow deficits, spending anomalies |
| Investment Analysis | Portfolio summary, holding performance, allocation, concentration risk, stock performance, trade history |
| Document RAG | Local document search and source references |

The orchestrator exposes 21 approved analytical and
retrieval tools.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend and agent implementation |
| DuckDB | Local analytical databases |
| SQL | Deterministic financial calculations |
| Kimball Modeling | Dimensional financial data architecture |
| Pandas | Data processing and visualization support |
| Streamlit | Interactive user interface |
| pypdf | PDF extraction and report generation |
| BM25 | Local document retrieval |
| Google Gemini | Optional external AI capabilities |
| unittest | Automated software evaluation |
| Git and GitHub | Collaboration and version control |

## Database Architecture

FinPilotAI uses two independent local DuckDB databases.

### Financial Database

`data/database/finpilot_db.duckdb`

| Schema | Table | Records |
|---|---|---:|
| RAW | PERSONAL_TRANSACTIONS | 806 |
| ANALYTICS | FACT_TRANSACTIONS | 806 |
| ANALYTICS | DIM_DATE | 432 |
| ANALYTICS | DIM_CATEGORY | 22 |
| ANALYTICS | DIM_ACCOUNT | 3 |
| ANALYTICS | DIM_MERCHANT | 65 |
| BUDGET_CASHFLOW | SYNTHETIC_BUDGETS | 72 |
| BUDGET_CASHFLOW | SYNTHETIC_CASHFLOW | 12 |
| INVESTMENTS | INVESTMENT_TRADES | 23 |
| INVESTMENTS | PORTFOLIO_HOLDINGS | 8 |
| MARKET | HISTORICAL_STOCK_PRICES | 192 |

The financial database contains 11 tables across five
schemas, with a Kimball dimensional model for transaction
analytics.

### Document Database

`data/database/finpilot_rag.duckdb`

| Table | Records |
|---|---:|
| RAG.DOCUMENTS | 4 |
| RAG.DOCUMENT_PAGES | 28 |
| RAG.DOCUMENT_CHUNKS | 68 |

Document extraction statistics:

- Indexed documents: 4
- Total pages: 28
- Searchable pages: 25
- Pages requiring review: 3
- Searchable coverage: 89.29%

Searchable coverage measures indexed pages, not
document answer accuracy.

## Installation and Setup

### 1. Prerequisites

- Git
- Python
- Approved project datasets
- Internet access for initial dependency installation

The project has been reproduced on two macOS laptops
using Python 3.9.6. Python 3.9 is past its end of life.

A supported Python version such as Python 3.12 is
recommended for future development, subject to
compatibility testing.

### 2. Clone the Development Branch

```bash
git clone -b yagna/streamlit-ui https://github.com/Ishita1327/FinPilotAI.git
cd FinPilotAI
```

### 3. Create a Virtual Environment

macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Windows setup has not yet been independently validated.

### 4. Install Dependencies

```bash
python -m pip install -r requirements.txt
python -m pip check
```

### 5. Configure Local Budget Limits

macOS:

```bash
cp -n config/budget_limits.example.json config/budget_limits.json
```

Windows PowerShell:

```powershell
if (!(Test-Path config/budget_limits.json)) {
    Copy-Item config/budget_limits.example.json config/budget_limits.json
}
```

Do not overwrite existing personalized budget settings.

### 6. Initialize Both Databases

Ensure all required and authorized datasets are
available before running the initialization scripts.

```bash
python src/pipelines/setup_all_databases.py
python src/pipelines/setup_rag_database.py
```

Both databases are generated locally.

Back up important local database changes before
rebuilding the datasets.

### 7. Run FinPilotAI

```bash
python -m streamlit run app.py
```

Open:

http://127.0.0.1:8501

The default local workflow does not require a
Gemini API key or Snowflake account.

### Optional Gemini Configuration

For supported standalone agent features requiring Gemini,
create a local `.env` file from `.env.example`
and configure your own API credentials.

Never commit API keys or actual `.env` files.

External API usage depends on model availability,
provider quotas and account configuration.

## Example Financial Questions

| Question | Agent |
|---|---|
| How much did I spend in July 2019? | Expense |
| Did I exceed my grocery budget in July 2019? | Budget |
| Show my subscriptions | Subscription |
| Show financial health for June 2019 | Risk |
| What was my portfolio worth in December 2025? | Investment |
| Search documents for payment due date | Document RAG |

## Verified Demonstration Results

| Metric | Result |
|---|---:|
| July 2019 income | $4,500.00 |
| July 2019 expenses | $2,551.12 |
| July 2019 net cash flow | $1,948.88 |
| July 2019 savings rate | 43.31% |
| Grocery budget | $300.00 |
| Grocery spending | $330.54 |
| Grocery budget excess | $30.54 |
| June 2019 cash flow deficit | $6,912.38 |
| July 2019 subscription spending | $24.59 |
| Historical subscription spending | $470.39 |
| December 2025 portfolio cost basis | $12,882.68 |
| December 2025 estimated market value | $17,198.47 |
| Unrealized portfolio gain | $4,315.79 |
| Gain relative to cost basis | 33.50% |

All results relate to the project demonstration datasets.
They do not represent current personal financial accounts
or live market valuations.

## Testing and Evaluation

Run the complete automated test suite:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

Latest recorded evaluation: December 4, 2026.

| Test Category | Passed |
|---|---:|
| Local answer formatting | 7 |
| Multi-agent orchestration | 9 |
| Subscription Dashboard | 4 |
| Financial Risk Dashboard | 4 |
| Investment Dashboard | 4 |
| Document Dashboard | 4 |
| Financial Reports | 4 |
| End-to-end integration | 4 |
| Total | 40 |

Additional evaluation results:

- All nine dashboard pages passed navigation testing.
- All six manually selected agent questions routed correctly.
- Financial and document database integrity checks passed.
- Risk and Reports results reconciled with raw SQL records
  for June and July 2019.
- PDF, CSV and JSON export tests passed.
- Local database setup was reproduced on a second Mac.

The recorded test suite completed in approximately
3.626 seconds on the second development laptop.

These results demonstrate the tested scenarios.
They do not establish general-purpose AI accuracy
or production-level reliability.

## Financial Report Generation

The Reports Dashboard combines expense, budget,
subscription and financial risk tools into a
consolidated monthly financial report.

Supported exports:

- PDF: human-readable monthly report
- CSV: executive summary metrics
- JSON: complete structured analysis

Subscription spending may already be included in
total expenses and must not be double counted.

## Data Sources

- Personal finance transaction dataset from Kaggle.
- Synthetic budget and cash flow datasets.
- Synthetic investment trades and portfolio holdings.
- Historical stock price files from Investing.com.
- Sample financial PDF documents.

Historical market coverage includes AAPL, AMC, BRK.B,
BLK, JPM, MSFT, NVDA and TSLA.

Dataset provenance, original source links, licensing
and redistribution permissions require final review.

Only authorized data should be shared or distributed.

## Security and Privacy

- API credentials remain in ignored local environment files.
- Generated databases remain local.
- Personalized budget configuration is excluded from Git.
- Financial analytical tools use read-only database access.
- Tool parameters are validated before execution.
- Local document retrieval does not send PDF content to Gemini.

Basic credential-pattern checks were performed on the
current repository contents.

A comprehensive security audit has not been performed.

## Known Limitations

- Historical and synthetic demonstration data.
- No live market data integration.
- Three PDF pages require extraction review.
- Local document search retrieves evidence rather than
  generating guaranteed answers to arbitrary questions.
- No dynamic PDF upload, OCR or reindexing interface.
- Rule-based routing supports predefined financial intents.
- Subscription candidates do not establish active subscriptions.
- Financial risk indicators are historical, not predictions.
- Portfolio gains exclude dividends and taxes.
- Basic text-based PDF report formatting.
- Python 3.9 dependency and SSL compatibility warnings.

## Snowflake to DuckDB Migration

The original project used Snowflake for financial analytics.

DuckDB was subsequently adopted to improve local
reproducibility, reduce cloud dependencies and support
development without a paid analytical database.

The original implementation is preserved in
`legacy/snowflake/`.

The final local implementation does not require Snowflake,
GCP, a deployed MCP server or an external vector database.

## Repository Structure

```text
FinPilotAI/
├── app.py
├── .streamlit/
├── config/
├── data/
│   ├── raw/
│   ├── processed/
│   ├── sample_documents/
│   └── database/
├── docs/
├── legacy/
│   └── snowflake/
├── sql/
├── src/
│   ├── agents/
│   ├── orchestration/
│   ├── pipelines/
│   └── ui/
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

Generated database files are excluded from Git.

## Technical Documentation

- [Multi-Agent Orchestration](docs/multi_agent_orchestration.md)
- [Document RAG Agent](docs/document_rag_agent.md)
- [Investment Analysis Agent](docs/investment_analysis_agent.md)
- [Financial Insights and Risk Agent](docs/financial_insights_risk_agent.md)
- [Development History](docs/development_history.md)

## Research Inspiration

FinPilotAI is inspired by FinRobot, an open-source AI
agent platform for financial applications.

Reference:
https://github.com/AI4Finance-Foundation/FinRobot

## Team

Academic AI Engineering Project — Group 9

- Ishita Sundriyal
- Yagna Patel

## Disclaimer

FinPilotAI is an educational software prototype.
Its outputs are intended for demonstration and
informational purposes, not professional financial advice.

## Financial Pulse — MCP Integration

Financial Pulse is a financial resilience and spending
intelligence feature within the existing AI Assistant.

### Features

- Savings rate and expense-to-income analysis
- Daily spending and financial breathing room
- Month-over-month spending comparison
- Three-month and six-month emergency reserve estimates
- Interactive savings opportunity simulator
- Break-even expense reduction analysis
- Rule-based financial insights
- Genuine MCP tool discovery and execution

### Architecture

Streamlit Financial Pulse → MCP Client → MCP Server →
Existing Expense Analysis Agent → DuckDB

The implementation uses the official MCP Python SDK
with local stdio communication.

### Optional MCP Environment

With Python 3.12 installed:

```bash
python3.12 -m venv .venv-mcp
.venv-mcp/bin/python -m pip install -r requirements-mcp.txt
```

Launch FinPilotAI normally and navigate to
AI Assistant > Financial Pulse.

The existing application remains functional without MCP.

### Final Evaluation

- 40 original regression tests passed
- 9 MCP integration tests passed
- 49 total automated tests passed
- Test execution time: 5.817 seconds
- Six existing agents preserved
- Nine existing dashboard pages preserved
- Local CPU execution without paid APIs

For full implementation details, see
[Financial Pulse MCP Documentation](docs/mcp_integration.md).
