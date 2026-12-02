# FinPilotAI


## Multi-Agent Orchestration - Development Update

The unified FinPilotAI assistant connects six specialized
agents through 21 approved financial tools.

Features:

- Local rule-based intent routing
- Validated financial tool parameters
- Deterministic financial answer formatting
- Local document retrieval
- No external API requests in local mode
- 16 passing automated test methods

Run the unified assistant:

    python src/orchestration/orchestrator.py

Run regression tests:

    python -m unittest discover -s tests -p "test_*.py" -v

See [Orchestration Documentation](docs/multi_agent_orchestration.md).

The Streamlit application is the next development phase.

---


## Document RAG Agent — Development Update

The sixth specialized FinPilotAI agent has completed
initial implementation and functional testing.

### Implemented Features

- PDF extraction using pypdf
- Separate local DuckDB document database
- Line-preserving document chunking
- BM25 document retrieval
- Document-specific search
- Optional Gemini evidence selection
- Structured JSON responses
- Deterministic citation validation
- Bounded validation retries
- Local search without external API requests

### Document Index

| Metric | Result |
|---|---:|
| Documents | 4 |
| Total pages | 28 |
| Searchable pages | 25 |
| Pages requiring review | 3 |
| Searchable chunks | 68 |
| RAG tables | 3 |
| Successful functional checks and scenarios | 53/53 |

Actual PDF answer accuracy and document permissions
remain under review. Gemini integration has been tested
using fictional financial information.

See [Document RAG Agent documentation](docs/document_rag_agent.md).

---


## Investment Analysis Agent — Development Update

The Investment Analysis Agent is implemented and tested.

Supported capabilities:

- Historical portfolio valuation
- Individual holding performance
- Portfolio allocation
- Concentration analysis
- Historical stock price comparisons
- Investment trade history

Validation:

- Analytics engine: 33/33 checks passed
- Agent integration: 20/20 checks passed
- Gemini routing regression: 8/8 checks passed

December 2025 estimated portfolio value: $17,198.47.
Unrealized gain relative to cost basis: $4,315.79 (33.50%).

See [Investment Analysis Agent documentation](docs/investment_analysis_agent.md).

Five of six planned specialized agents are implemented.
Document RAG is next, followed by multi-agent orchestration
and Streamlit dashboard integration.

This update supersedes earlier investment development
status information below.


## Development Update - Financial Insights & Risk

The fourth specialized AI agent is implemented and validated.

Supported tools:

- Monthly financial health
- Cash flow deficit detection
- Historical spending anomaly detection
- Budget risk analysis

Completed 60/60 planned functional checks and conversational
scenarios, including regression checks.

Run the agent:

```bash
python src/agents/financial_insights_risk_agent.py
```

See the [Financial Insights & Risk Agent documentation](docs/financial_insights_risk_agent.md)
for architecture, validated results, testing and limitations.

Four of six planned specialized agents are now implemented.
Investment Analysis and Document RAG are next, followed by
multi-agent orchestration and Streamlit integration.

This update supersedes the earlier development status
for the Financial Insights & Risk Agent below.


**Multi-Agent AI-Powered Personal Finance Intelligence**

FinPilotAI is a research-inspired financial assistant designed
to simplify personal finance management through specialized AI
agents, deterministic financial analytics and natural language
interaction.

Inspired by FinRobot, the system combines Google Gemini with
approved Python analytical tools and DuckDB to generate
data-grounded financial insights rather than relying on a
large language model alone for numerical calculations.

## Project Objectives

- Automate expense analysis, budget planning and subscription tracking.
- Analyze financial trends, cash flow and potential financial risks.
- Support portfolio analysis using historical market data.
- Reduce numerical hallucinations through deterministic SQL calculations.
- Enable retrieval-grounded financial document analysis.
- Provide a unified conversational interface and financial dashboard.

## Features and Development Status

| Component | Function | Status |
| --- | --- | --- |
| Expense Analysis Agent | Spending summaries, category analysis and expense anomalies | Implemented and tested |
| Budget Planning Agent | Budget comparisons and historical spending-based suggestions | Implemented and tested |
| Subscription Analysis Agent | Recurring payment candidates and subscription spending | Implemented and tested |
| Financial Insights & Risk Agent | Cash flow, financial trends and risk indicators | Analytics foundation implemented |
| Investment Analysis Agent | Portfolio and historical market analysis | Database ready; agent pending |
| Document RAG Agent | Retrieval-grounded financial document question answering | Planned |
| Agent Orchestrator | Intelligent routing between specialized agents | Planned |
| Streamlit Dashboard | Unified chat and financial visualizations | Planned |
| DuckDB Migration | Local analytical database infrastructure | Completed and tested |

## Current System Architecture

```mermaid
flowchart TD
    U[User] --> A[Specialized Financial Agent]
    A --> G[Gemini Tool Selection]
    G --> T[Approved Python Analytical Tools]
    T --> D[(DuckDB)]
    C[Source CSV Datasets] --> P[Database Setup Pipelines]
    P --> D
    D --> Q[Deterministic SQL Results]
    Q --> S[Gemini Grounded Explanation]
    S --> U
```

### How It Works

1. The user submits a natural language financial question.
2. Gemini selects an approved analytical tool.
3. Python validates the tool and its parameters.
4. DuckDB executes the financial SQL queries.
5. Calculated results are returned to Gemini.
6. Gemini generates a natural language explanation grounded in
   the analytical results.

The database performs the numerical calculations, while Gemini
handles natural language understanding and explanation.

## Target Multi-Agent Architecture

```mermaid
flowchart TD
    U[User] --> UI[Streamlit Dashboard]
    UI --> O[Agent Orchestrator]

    O --> E[Expense Analysis Agent]
    O --> B[Budget Planning Agent]
    O --> S[Subscription Analysis Agent]
    O --> F[Financial Insights and Risk Agent]
    O --> I[Investment Analysis Agent]
    O --> R[Document RAG Agent]

    E --> T[Approved Analytical Tools]
    B --> T
    S --> T
    F --> T
    I --> T

    T --> D[(DuckDB)]
    DOC[Financial Documents] --> R

    D --> G[Gemini Response Generation]
    R --> G
    G --> UI
```

The orchestrator, document retrieval system, remaining agents
and Streamlit dashboard represent the target architecture
and are not yet fully implemented.

## Technology Stack

| Technology | Purpose |
| --- | --- |
| Python | Backend logic and agent development |
| Google Gemini API | Tool selection and natural language responses |
| DuckDB | Local analytical database and SQL execution |
| SQL | Deterministic financial calculations |
| Kimball Dimensional Modeling | Structured financial analytics |
| Pandas | Data exploration and preprocessing |
| Streamlit | Planned dashboard and conversational interface |
| RAG | Planned financial document retrieval |
| Git and GitHub | Version control and collaboration |
| Snowflake | Archived original database implementation |

DuckDB runs locally without requiring a paid cloud database.
Gemini remains an external API dependency.

## Database Architecture

FinPilotAI uses five DuckDB schemas containing eleven tables.

| Schema | Table | Records |
| --- | --- | ---: |
| RAW | PERSONAL_TRANSACTIONS | 806 |
| ANALYTICS | DIM_DATE | 432 |
| ANALYTICS | DIM_CATEGORY | 22 |
| ANALYTICS | DIM_ACCOUNT | 3 |
| ANALYTICS | DIM_MERCHANT | 65 |
| ANALYTICS | FACT_TRANSACTIONS | 806 |
| BUDGET_CASHFLOW | SYNTHETIC_BUDGETS | 72 |
| BUDGET_CASHFLOW | SYNTHETIC_CASHFLOW | 12 |
| INVESTMENTS | INVESTMENT_TRADES | 23 |
| INVESTMENTS | PORTFOLIO_HOLDINGS | 8 |
| MARKET | HISTORICAL_STOCK_PRICES | 192 |

The current database contains 2,441 total table rows, including
dimensional records and transactions represented in both RAW
and FACT tables.

### Kimball Dimensional Model

```mermaid
flowchart TD
    F[FACT_TRANSACTIONS] --> D[DIM_DATE]
    F --> C[DIM_CATEGORY]
    F --> A[DIM_ACCOUNT]
    F --> M[DIM_MERCHANT]
```

The dimensional model supports financial analysis across
dates, spending categories, accounts and merchants.

Financial monetary columns use fixed-precision decimal types
where configured. Agents access the database through a
read-only connection.

## Snowflake to DuckDB Migration

FinPilotAI was initially developed using Snowflake as its
cloud-based analytical data warehouse.

The project subsequently migrated to DuckDB to improve local
development accessibility, reduce cloud database dependencies
and support reproducible database initialization for both
team members.

### Migration Achievements

- Migrated all three existing AI agents.
- Migrated all seven existing analytics pipelines.
- Recreated the Kimball dimensional model.
- Imported budget, cash flow and investment datasets.
- Imported historical market data for eight companies.
- Configured fixed-precision financial data types.
- Implemented read-only database connections for agents.
- Verified complete database reproducibility.

The original Snowflake implementation is preserved in
[legacy/snowflake/](legacy/snowflake/) for academic documentation
and historical reference.

Snowflake is no longer required to run the current system.

## Testing and Validation

| Validation | Result |
| --- | --- |
| Database table counts | 11/11 passed |
| Financial integrity checks | 5/5 passed |
| Kimball model checks | 8/8 passed |
| Read-only connection check | 1/1 passed |
| Fresh database reproducibility | 11/11 passed |
| Existing AI agents | 3/3 tested successfully |
| Analytics pipelines | 7/7 executed successfully |

A total of 36 database validation checks passed during the
migration.

The fresh database test recreated the database in an isolated
temporary directory and compared column definitions, record
counts and complete row contents for all eleven tables.

### Example Verified Financial Results

| Financial Metric | Result |
| --- | ---: |
| July 2019 income | $4,500.00 |
| July 2019 expenses | $2,551.12 |
| July 2019 net cash flow | $1,948.88 |
| July 2019 grocery expenses | $330.54 |
| June 2019 expenses | $10,912.38 |
| Average monthly expenses | $3,002.02 |
| Subscription candidate payments | 41 |
| Total subscription candidate spending | $470.39 |

These results relate to the project datasets and are not
live financial information.

Further research evaluation will examine tool selection accuracy,
response grounding, numerical reliability and latency.

## Data Sources

The project uses:

- Personal finance transaction data and cleaned CSV records.
- Synthetic budget and cash flow datasets.
- Synthetic investment trades and portfolio holdings.
- Historical stock price datasets for eight companies.
- Sample financial documents for planned RAG development.

### Historical Market Coverage

| Company | Ticker |
| --- | --- |
| Apple | AAPL |
| AMC Entertainment Holdings | AMC |
| Berkshire Hathaway Class B | BRK.B |
| BlackRock | BLK |
| JPMorgan | JPM |
| Microsoft | MSFT |
| NVIDIA | NVDA |
| Tesla | TSLA |

The imported market dataset contains 192 monthly observations
covering November 2024 through October 2026.

Historical prices are taken from the supplied CSV datasets
and are not live market quotations.

Synthetic datasets are maintained separately from the original
personal transaction dataset.

Dataset provenance, licensing and redistribution permissions
must be verified before public distribution.

## Repository Structure

```text
FinPilotAI/
├── config/
│   └── budget_limits.example.json
├── data/
│   ├── raw/
│   │   ├── budget_cashflow/
│   │   ├── historical_market/
│   │   ├── investments/
│   │   └── personal_finance/
│   ├── processed/
│   ├── sample_documents/
│   └── database/                 # Generated locally
├── legacy/
│   └── snowflake/                # Historical implementation
├── sql/
│   └── finpilot_duckdb_model.sql
├── src/
│   ├── agents/
│   │   ├── expense_analysis_agent.py
│   │   ├── budget_planning_agent.py
│   │   └── subscription_analysis_agent.py
│   └── pipelines/
│       ├── duckdb_connection.py
│       ├── setup_duckdb.py
│       ├── import_financial_datasets.py
│       ├── import_market_data.py
│       ├── setup_all_databases.py
│       ├── financial_analytics.py
│       ├── financial_insights.py
│       ├── expense_anomalies.py
│       ├── subscription_analytics.py
│       ├── category_analytics.py
│       ├── validate_expenses.py
│       └── read_transactions.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

The tree highlights the main implemented components.
Additional development directories may also exist.

## Installation and Setup

### 1. Prerequisites

- Python
- Git
- A Google Gemini API key
- Access to the approved project datasets

The migration was tested using Python 3.9.6.
An upgrade to a supported Python version is recommended
for future development and requires compatibility testing.

### 2. Clone the Repository

```bash
git clone https://github.com/Ishita1327/FinPilotAI.git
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

### 4. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure Gemini

For a new installation, create a local environment file.

```bash
cp .env.example .env
```

On Windows PowerShell, use:

```powershell
Copy-Item .env.example .env
```

Open `.env` in your editor and replace the placeholder
with your own Gemini API key.

```text
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

Do not overwrite an existing working environment file.
Never commit or share actual API keys.

### 6. Configure Example Budget Limits

For a new installation:

```bash
cp config/budget_limits.example.json config/budget_limits.json
```

On Windows PowerShell, use:

```powershell
Copy-Item config/budget_limits.example.json config/budget_limits.json
```

The example configuration provides monthly category limits.
Users may customize their local configuration.

Do not overwrite existing personalized budget settings.

### 7. Initialize the Complete DuckDB Database

From the repository root, run:

```bash
python src/pipelines/setup_all_databases.py
```

This creates the local database at:

```text
data/database/finpilot_db.duckdb
```

The setup script imports all required datasets and creates
the Kimball dimensional model.

The required CSV files must be available locally.

Running the setup again rebuilds the imported tables from
the source datasets. Back up any important local changes
before rebuilding.

Each team member maintains an independent local database.
The initial database contents are reproducible, but local
database changes are not automatically synchronized.

## Running the AI Agents

### Expense Analysis Agent

```bash
python src/agents/expense_analysis_agent.py
```

Example questions:

- How much did I spend on groceries in July 2019?
- What was my financial summary for July 2019?
- Which months had unusually high expenses?

### Budget Planning Agent

```bash
python src/agents/budget_planning_agent.py
```

Example questions:

- Did I exceed my grocery budget in July 2019?
- Show my budget overview for July 2019.
- Suggest a grocery budget for August 2019.

### Subscription Analysis Agent

```bash
python src/agents/subscription_analysis_agent.py
```

Example questions:

- Which potential recurring subscriptions do I have?
- How much did I spend on subscriptions in July 2019?
- Show my Netflix payment history.

Subscription candidates indicate observed recurring payments.
They do not prove that subscriptions are currently active.

## Running Financial Analytics

```bash
python src/pipelines/financial_analytics.py
python src/pipelines/category_analytics.py
python src/pipelines/financial_insights.py
python src/pipelines/expense_anomalies.py
python src/pipelines/subscription_analytics.py
python src/pipelines/validate_expenses.py
python src/pipelines/read_transactions.py
```

## Gemini Tool Selection Tests

```bash
python src/agents/expense_analysis_agent.py --test-gemini
python src/agents/budget_planning_agent.py --test-gemini
python src/agents/subscription_analysis_agent.py --test-gemini
```

These tests require a working Gemini API key and model access.

## Security and Collaboration

- Keep API keys and credentials in the ignored local .env file.
- Do not commit virtual environments or generated database files.
- Keep personalized budget settings local.
- Use read-only database connections for analytical agents.
- Validate tool selections and SQL parameters.
- Share only approved and appropriately licensed datasets.
- Use Git branches and review changes before merging.
- Keep historical implementations separate from active code.

Financial outputs are intended for educational and
informational purposes, not professional financial advice.

## Development Roadmap

- [x] Personal finance data preparation
- [x] Original Snowflake database implementation
- [x] Expense Analysis Agent
- [x] Budget Planning Agent
- [x] Subscription Analysis Agent
- [x] DuckDB migration
- [x] Kimball dimensional model migration
- [x] Financial dataset integration
- [x] Database regression and reproducibility testing
- [x] Financial insights analytics foundation
- [ ] Financial Insights and Risk Agent
- [ ] Investment Analysis Agent
- [ ] Financial Document RAG Agent
- [ ] Multi-Agent Orchestrator
- [ ] Streamlit Dashboard
- [ ] Integrated end-to-end evaluation

## Research Inspiration

FinPilotAI is inspired by FinRobot: An Open-Source AI Agent
Platform for Financial Applications using Large Language Models.

The project adapts specialized financial agents and
tool-grounded analytical approaches to personal finance.

Reference:
https://github.com/AI4Finance-Foundation/FinRobot

## Team

Developed by Ishita and Yagna as an academic group project.

Repository:
https://github.com/Ishita1327/FinPilotAI
