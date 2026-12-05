# FinPilotAI

### Multi-Agent Personal Finance Intelligence

![Python](https://img.shields.io/badge/Python-3.x-blue)
![DuckDB](https://img.shields.io/badge/DuckDB-1.3.2-yellow)
![Streamlit](https://img.shields.io/badge/Streamlit-1.49.1-red)
![MCP](https://img.shields.io/badge/MCP-1.30.0-olive)
![Tests](https://img.shields.io/badge/Tests-49%20Passing-green)
![Mode](https://img.shields.io/badge/Execution-Local-brightgreen)

## Project Overview

FinPilotAI is an academic AI Engineering project that
integrates specialized financial agents, deterministic
SQL analytics, document retrieval and an interactive
Streamlit dashboard.

The system enables users to analyze expenses, budgets,
subscriptions, cash flow, historical investments and
financial documents through a unified interface.

Financial Pulse extends this interface with Model
Context Protocol (MCP)-powered financial resilience
analysis and interactive savings simulation.

The project emphasizes numerical reliability,
traceable results, modular architecture and
reproducible local execution.

## Competency Question

**How can fragmented financial data become reliable,
actionable insights for better personal financial decisions?**

FinPilotAI addresses the challenge of fragmented
financial information by combining financial analytics,
document intelligence and interactive financial
planning into a unified platform.

## Project Objectives

- Consolidate fragmented financial information.
- Automate financial analysis through specialized agents.
- Reduce numerical hallucinations using deterministic SQL.
- Provide natural-language financial tool routing.
- Retrieve relevant evidence from financial documents.
- Support reproducible development without paid cloud services.
- Enable standardized financial tool access through MCP.
- Support financial resilience analysis and interactive planning.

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
| Financial Pulse | MCP-powered financial resilience and savings simulation | Implemented |

Financial Pulse is an additional mode within AI Assistant,
not a separate dashboard page.

The application contains nine dashboard pages and uses
an Ivory Editorial color scheme with warm ivory
backgrounds and green accents.

## System Architecture

FinPilotAI contains six specialized agents and one
central orchestration layer.

The local orchestrator performs rule-based intent routing,
parameter validation and deterministic answer formatting.

Financial Pulse introduces a dedicated MCP client-server
communication pathway that invokes an existing financial
analytical tool through the same orchestrator.

![FinPilotAI System Architecture](system_architecture.png)

*System architecture illustrating the six specialized
agents, financial databases, data ingestion pipelines,
document retrieval and Financial Pulse MCP integration.*

### Architecture Workflow

1. The user interacts with the Streamlit dashboard.
2. The orchestrator identifies the financial intent
   and selects the corresponding specialized agent.
3. Financial agents execute approved analytical tools.
4. Financial results are retrieved from DuckDB.
5. The Document RAG Agent retrieves relevant document
   passages using BM25. For authorized document questions
   in AI Chat, Gemini selects direct answers supported
   by validated source quotations and PDF page references.
6. Financial Pulse establishes a local MCP session.
7. The MCP client discovers and invokes the existing
   monthly expense summary tool.
8. The MCP server returns financial resilience indicators.
9. Results are displayed through the unified dashboard.

MCP is implemented specifically through Financial Pulse.
The remaining financial agents continue to operate
through the existing local orchestration architecture.

### End-to-End Data Flow

![FinPilotAI End-to-End Data Flow](end_to_end_data_flow.png)

Financial datasets undergo cleaning, transformation
and validation before being loaded into DuckDB.

The Kimball dimensional model supports consistent
financial aggregation and reporting.

Financial documents undergo page-level extraction,
searchability assessment and text chunking before
being indexed for BM25 retrieval.

The orchestration layer connects these analytical
capabilities to the user interface.

## Specialized Agents

| Agent | Supported Capabilities |
|---|---|
| Expense Analysis | Monthly summaries, category spending, high spending months, largest expenses |
| Budget Planning | Budget status, budget overview, budget suggestions |
| Subscription Analysis | Subscription candidates, spending, merchant history |
| Financial Insights and Risk | Monthly health, budget risk, cash flow deficits, spending anomalies |
| Investment Analysis | Portfolio summary, holding performance, allocation, concentration risk, stock performance, trade history |
| Document RAG | BM25 retrieval, Gemini-powered document answers and validated source references |

The orchestrator exposes 21 approved analytical
and retrieval tools.

Financial Pulse exposes one existing expense-analysis
capability through MCP rather than introducing a
seventh financial agent.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend and agent implementation |
| DuckDB | Local analytical databases |
| SQL | Deterministic financial calculations |
| Kimball Modeling | Dimensional financial data architecture |
| Pandas | Data processing and visualization support |
| Streamlit | Interactive user interface |
| MCP Python SDK | Standardized financial tool discovery and execution |
| pypdf | PDF extraction and report generation |
| BM25 | Local document retrieval |
| Google Gemini | Evidence-based financial document answers and optional AI capabilities |
| unittest | Automated software evaluation |
| Git and GitHub | Collaboration and version control |

### Technology Selection

- Python and Pandas support modular financial data
  processing and analytical development.
- DuckDB provides lightweight, locally executable
  analytical database functionality.
- SQL enables deterministic and traceable financial
  calculations.
- Kimball modeling supports consistent financial
  aggregation across multiple dimensions.
- Streamlit enables rapid development of interactive
  analytical dashboards.
- MCP provides standardized client-server tool access.
- pypdf and BM25 support lightweight local document
  extraction and relevance-based retrieval.
- Gemini provides evidence-based document answers
  through the unified AI Assistant, with deterministic
  citation validation and local retrieval fallback.
- unittest and GitHub support reproducible evaluation
  and traceable collaboration.

The default local assistant uses rule-based routing
and deterministic calculations rather than relying
on externally generated financial numbers.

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
schemas, with a Kimball dimensional model for
transaction analytics.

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

Searchable coverage measures indexed pages,
not document answer accuracy.

## Document Intelligence — Gemini-Powered RAG

FinPilotAI provides evidence-based financial document
answers directly through its unified AI Assistant.

The document intelligence pipeline combines:

1. PDF text extraction using pypdf.
2. Extraction quality assessment and text chunking.
3. Document storage in DuckDB.
4. BM25 relevance-based passage retrieval.
5. Gemini-powered answer and evidence selection.
6. Deterministic validation of source quotations.
7. Direct document answers with PDF filenames and page references.

Example questions:

- What is my payment due date?
- What is my minimum payment amount?
- What is my outstanding balance?
- What is the late payment fee?

Gemini is used for authorized document questions.
The existing financial agents continue to execute
deterministic analytical calculations using SQL.

If Gemini is unavailable, external processing is disabled,
or sufficient evidence cannot be established, the application
retains local document retrieval.

### Verified Document Answer

A live demonstration successfully retrieved the following
evidence from the sample credit card statement:

| Field | Result |
|---|---|
| Question | What is my payment due date? |
| Agent | Document RAG Agent |
| Retrieval | BM25 |
| Answer selection | Gemini |
| Retrieved answer | Payment Due Date: 1/23/XX |
| Source | Credit_Card_Statement.pdf |
| PDF page | 1 |

The masked year is preserved as displayed in the source
rather than inferred or generated.

This demonstration verifies one document-answer scenario,
not general LLM accuracy.

## Financial Pulse — MCP Integration

Financial Pulse is a financial resilience and spending
intelligence feature within the existing AI Assistant.

### Features

- Savings rate and expense-to-income analysis.
- Daily spending and financial breathing room.
- Month-over-month spending comparison.
- Three-month and six-month emergency reserve estimates.
- Interactive savings opportunity simulator.
- Break-even expense reduction analysis.
- Rule-based financial insights.
- Genuine MCP tool discovery and execution.

### MCP Architecture

Streamlit Financial Pulse → MCP Client → MCP Server →
Existing Python Orchestrator → Expense Analysis Agent →
DuckDB

The implementation uses the official MCP Python SDK
with local standard input/output (stdio) communication.

The MCP client initializes a session, discovers the
available financial tool and invokes
`monthly_expense_summary`.

The MCP server retrieves current and previous-month
financial results through the existing Expense Agent
and calculates additional resilience indicators.

The structured results are returned through MCP and
displayed within Financial Pulse.

### MCP Execution Details

| Component | Implementation |
|---|---|
| SDK | MCP Python SDK 1.30.0 |
| Observed protocol version | 2025-11-25 |
| Transport | Local stdio |
| Server | FinPilotAI Financial Pulse |
| Exposed tool | monthly_expense_summary |
| Database | DuckDB |
| Processing | Local CPU |
| Tool discovery | Verified |
| Tool execution | Verified |

### Financial Resilience Calculations

| Indicator | Calculation |
|---|---|
| Savings rate | Net cash flow divided by income, multiplied by 100 |
| Expense-to-income ratio | Expenses divided by income, multiplied by 100 |
| Daily spending | Monthly expenses divided by calendar days |
| Financial breathing room | Maximum of net cash flow and zero |
| Monthly spending change | Percentage change from previous-month expenses |
| Emergency reserve | Monthly expenses multiplied by 3 or 6 |
| Potential monthly savings | Expenses multiplied by hypothetical reduction percentage |
| Annualized savings opportunity | Potential monthly savings multiplied by 12 |
| Break-even reduction | Cash flow deficit divided by expenses, multiplied by 100 |

Percentage calculations require valid denominators.

Emergency reserve estimates are illustrative targets,
not actual account balances.

Savings simulations assume unchanged income and
consistent expense reductions. They do not represent
financial forecasts.

For full implementation details, see
[Financial Pulse MCP Documentation](docs/mcp_integration.md).

## Installation and Setup

### 1. Prerequisites

- Git
- Python
- Python 3.12 for Financial Pulse
- Approved project datasets
- Internet access for initial dependency installation

The base application was tested on macOS using
Python 3.9.6. Python 3.9 is past its end of life.

The MCP implementation uses an isolated Python 3.12
environment to preserve existing dependencies.

### 2. Clone the Main Branch

```bash
git clone -b main https://github.com/Ishita1327/FinPilotAI.git
cd FinPilotAI
```

For an existing local repository:

```bash
git switch main
git pull --ff-only origin main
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

### 7. Enable Financial Pulse (MCP)

With Python 3.12 installed on macOS or Linux:

```bash
python3.12 -m venv .venv-mcp
.venv-mcp/bin/python -m pip install -r requirements-mcp.txt
.venv-mcp/bin/python -m pip check
```

Alternatively, using an existing uv installation:

```bash
uv python install 3.12
uv venv --python 3.12 --seed .venv-mcp
.venv-mcp/bin/python -m pip install -r requirements-mcp.txt
```

Verify MCP communication independently:

```bash
.venv-mcp/bin/python -m src.integrations.mcp_client 2019-07
```

The original application remains functional without MCP.
The separate MCP environment is required for Financial Pulse.

The current MCP launcher uses a POSIX virtual environment
path. Windows MCP execution has not been implemented
or independently validated.

### 8. Run FinPilotAI

```bash
source .venv/bin/activate
python -m streamlit run app.py
```

Open:

http://127.0.0.1:8501

Navigate to **AI Assistant > Financial Pulse** to
access the MCP-powered financial planning feature.

The default local workflow does not require a Gemini
API key, Snowflake account or paid cloud service.

The application URL is local to the computer running
Streamlit and is not a publicly hosted deployment.

### Optional Gemini Configuration

The default local financial analytics workflow does not
require an external API key.

To enable Gemini-powered document answers in AI Chat,
create a local `.env` file containing:

```dotenv
GEMINI_API_KEY=your_api_key_here
FINPILOT_GEMINI_RAG=true
FINPILOT_GEMINI_DOCUMENT=Credit_Card_Statement.pdf
```

Obtain an API key through
[Google AI Studio](https://aistudio.google.com/apikey).

Only configure a document that is authorized for external
processing. Questions and retrieved passages from the
configured PDF may be submitted to Gemini.

Never commit the `.env` file or API credentials to GitHub.

Validate Gemini connectivity using fictional financial data:

```bash
python src/agents/document_rag_agent.py --test-gemini
```

Launch the application:

```bash
python -m streamlit run app.py
```

Navigate to AI Assistant, select AI Chat and ask:

```text
What is my payment due date?
```

Gemini identifies supporting document quotations, which
are validated before being displayed with source references.

API availability, model access, quotas and connectivity
depend on the configured Gemini account. Local retrieval
remains available if external processing is unavailable.

## Example Financial Questions

| Question | Agent |
|---|---|
| How much did I spend in July 2019? | Expense |
| Did I exceed my grocery budget in July 2019? | Budget |
| Show my subscriptions | Subscription |
| Show financial health for June 2019 | Risk |
| What was my portfolio worth in December 2025? | Investment |
| What is my payment due date? | Document RAG + Gemini |
| What is my minimum payment amount? | Document RAG + Gemini |
| Search documents for payment due date | Document RAG |

### Financial Pulse Demonstration

1. Navigate to AI Assistant.
2. Select Financial Pulse.
3. Choose July 2019.
4. Generate the financial snapshot.
5. Review financial resilience and spending indicators.
6. Explore emergency reserve estimates.
7. Adjust the savings opportunity simulator.
8. Compare results with June 2019.
9. Expand the technical execution details to inspect MCP.

This workflow demonstrates financial analysis from
user input through MCP communication, database
retrieval and interactive visualization.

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

### Financial Pulse Comparison

| Metric | May 2019 | June 2019 | July 2019 |
|---|---:|---:|---:|
| Income | $4,000.00 | $4,000.00 | $4,500.00 |
| Expenses | $2,253.41 | $10,912.38 | $2,551.12 |
| Net cash flow | $1,746.59 | -$6,912.38 | $1,948.88 |
| Savings rate | 43.66% | -172.81% | 43.31% |

### Financial Pulse Resilience Results

| Metric (July 2019) | Result |
|---|---:|
| Expense-to-income ratio | 56.69% |
| Daily spending rate | $82.29 |
| Financial breathing room | $1,948.88 |
| Previous-month expenses | $10,912.38 |
| Monthly spending change | -76.62% |
| Three-month expense reserve | $7,653.36 |
| Six-month expense reserve | $15,306.72 |

These results relate to historical and synthetic
demonstration datasets. They do not represent current
financial accounts or live market valuations.

## Testing and Evaluation

Run the complete automated test suite after configuring
both environments, initializing both databases and
configuring the example budget limits:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

Without the optional MCP environment, the nine MCP
integration tests are skipped.

Latest recorded local evaluation:
December 4, 2026 (US Eastern time).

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
| Financial Pulse MCP integration | 9 |
| **Total** | **49** |

### Final Recorded Test Output

```text
Ran 49 tests in 6.808s

OK
```

### Evaluation Summary

| Evaluation Metric | Result |
|---|---|
| Original regression tests | 40/40 passed |
| MCP integration tests | 9/9 passed |
| Total automated tests | 49/49 passed |
| Recorded test pass rate | 100% |
| Recorded execution time | 6.808 seconds |
| Dashboard navigation checks | 9/9 passed |
| Selected manual agent-routing scenarios | 6/6 passed |
| Document searchable page coverage | 89.29% |

### Validation Methodology

- All nine dashboard pages passed navigation testing.
- All six manually selected agent questions routed correctly.
- Financial and document database integrity checks passed.
- Risk and Reports results reconciled with raw SQL records
  for June and July 2019.
- PDF, CSV and JSON export tests passed.
- Local database setup was reproduced on a second Mac.
- MCP tool discovery and invocation were verified.
- Financial Pulse results were validated across multiple months.
- Spending comparison and emergency reserve calculations
  passed integration tests.

The original 40-test evaluation completed in approximately
3.626 seconds. The final recorded local evaluation
completed all 49 tests in 6.808 seconds.

These results demonstrate correctness for the tested
scenarios. They do not establish general-purpose
AI accuracy or production-level reliability.

Manual verification of the advanced simulator and
independent reproduction of the complete MCP setup
on the second laptop remain separate verification tasks.


### Gemini Document RAG Validation

The Gemini-powered document-answer integration was
validated separately from the existing automated test suite.

| Validation | Recorded result |
|---|---|
| Synthetic Gemini document test | Passed |
| Fictional late payment fee extraction | Correct: $25 |
| Live payment due date question | Passed |
| Validated source quotation | Displayed |
| PDF filename and page reference | Displayed |
| Existing automated regression and MCP tests | 49/49 passed |
| Latest recorded execution time | 6.808 seconds |

The automated test suite contains 40 existing regression
tests and 9 MCP integration tests. Gemini validation
was performed separately through the synthetic test and
live application demonstration.

The automated test pass rate does not represent general
LLM accuracy or guarantee production reliability.

## Financial Report Generation

The Reports Dashboard combines expense, budget,
subscription and financial risk tools into a
consolidated monthly financial report.

Supported exports:

- PDF: human-readable monthly report.
- CSV: executive summary metrics.
- JSON: complete structured analysis.

Subscription spending may already be included in
total expenses and must not be double counted.

## Data Sources

| Dataset | Origin | Repository Location |
|---|---|---|
| Personal finance transactions | Kaggle | [Personal finance data](data/raw/personal_finance/) |
| Processed transactions | Cleaned financial data | [Processed data](data/processed/) |
| Synthetic budgets and cash flow | Project demonstration data | [Budget and cash flow](data/raw/budget_cashflow/) |
| Synthetic trades and holdings | Project demonstration data | [Investment datasets](data/raw/investments/) |
| Historical stock prices | Investing.com | [Historical market data](data/raw/historical_market/) |
| Sample financial PDFs | Sample financial documents | [Sample documents](data/sample_documents/) |

Historical market coverage includes AAPL, AMC, BRK.B,
BLK, JPM, MSFT, NVDA and TSLA.

Dataset provenance, exact original source links,
licensing and redistribution permissions require
final review.

Only authorized data should be shared or distributed.

## Security and Privacy

- API credentials remain in ignored local environment files.
- Generated databases remain local.
- Personalized budget configuration is excluded from Git.
- Financial analytical tools use read-only database access.
- Tool parameters are validated before execution.
- Local document retrieval does not send PDF content to Gemini.
- Gemini-powered document answers require explicit local configuration
  and authorization for the selected PDF.
- Only the question and retrieved passages from the configured document
  are submitted to Gemini for evidence selection.
- Generated quotations are validated against the retrieved source text.
- Financial SQL calculations and MCP execution remain local.
- If Gemini is unavailable or evidence is insufficient,
  local document retrieval remains available.
- MCP uses local stdio communication.
- Python virtual environments remain excluded from Git.

Basic credential-pattern checks were performed on the
repository contents.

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
- MCP currently exposes one existing analytical capability.
- Emergency reserve estimates are not actual account balances.
- Savings simulations are hypothetical rather than predictions.

## Snowflake to DuckDB Migration

The original project used Snowflake for financial analytics.

DuckDB was subsequently adopted to improve local
reproducibility, reduce cloud dependencies and support
development without a paid analytical database.

The original implementation is preserved in
`legacy/snowflake/`.

The final local implementation does not require
Snowflake, GCP deployment or an external vector database.

Financial Pulse uses a locally executed MCP server
and client communicating through stdio.

## Repository Structure

```text
FinPilotAI/
├── app.py
├── system_architecture.png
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
├── notebooks/
├── sql/
├── src/
│   ├── agents/
│   ├── integrations/
│   │   ├── __init__.py
│   │   ├── mcp_client.py
│   │   └── mcp_server.py
│   ├── orchestration/
│   ├── pipelines/
│   └── ui/
│       └── financial_pulse.py
├── tests/
│   └── test_mcp_integration.py
├── .env.example
├── .gitignore
├── requirements.txt
├── requirements-mcp.txt
└── README.md
```

Generated database files and virtual environments
are excluded from Git.

## Technical Documentation

- [Final Project Presentation (PDF)](docs/FinPilot_Project.pdf)

- [Multi-Agent Orchestration](docs/multi_agent_orchestration.md)
- [Document RAG Agent](docs/document_rag_agent.md)
- [Investment Analysis Agent](docs/investment_analysis_agent.md)
- [Financial Insights and Risk Agent](docs/financial_insights_risk_agent.md)
- [Financial Pulse and MCP Integration](docs/mcp_integration.md)
- [Archived Development History](docs/development_history.md)
- [Financial Database Setup](src/pipelines/setup_all_databases.py)
- [Document Database Setup](src/pipelines/setup_rag_database.py)
- [MCP Server](src/integrations/mcp_server.py)
- [MCP Client](src/integrations/mcp_client.py)
- [MCP Integration Tests](tests/test_mcp_integration.py)

## Project Log

The following log summarizes the major development
milestones and recorded project contributions.

| Period | Development Activity | Contributor | Reference |
|---|---|---|---|
| October 2026 | Repository setup, Snowflake analytics and Kimball modeling | Ishita | [6432fee](https://github.com/Ishita1327/FinPilotAI/commit/6432fee) |
| October 2026 | Personal finance EDA and cleaned transactions | Yagna | [1fd6e1a](https://github.com/Ishita1327/FinPilotAI/commit/1fd6e1a) |
| November 2026 | Expense Agent and optional Gemini integration | Ishita and Yagna | [56eb134](https://github.com/Ishita1327/FinPilotAI/commit/56eb134) |
| November 2026 | Budget, subscription and financial insight agents | Ishita | [1023851](https://github.com/Ishita1327/FinPilotAI/commit/1023851) |
| December 2, 2026 | Snowflake-to-DuckDB migration | Ishita | [44ab55a](https://github.com/Ishita1327/FinPilotAI/commit/44ab55a) |
| December 2, 2026 | Financial Risk Agent | Ishita | [2661e58](https://github.com/Ishita1327/FinPilotAI/commit/2661e58) |
| December 2, 2026 | Investment Analysis Agent | Ishita | [725e287](https://github.com/Ishita1327/FinPilotAI/commit/725e287) |
| December 2, 2026 | Document RAG Agent | Ishita | [0bdf4a0](https://github.com/Ishita1327/FinPilotAI/commit/0bdf4a0) |
| December 2, 2026 | Unified multi-agent orchestration | Ishita | [ab755f7](https://github.com/Ishita1327/FinPilotAI/commit/ab755f7) |
| December 4, 2026 | Initial Streamlit application, expense and budget interfaces | Ishita | [2a006c4](https://github.com/Ishita1327/FinPilotAI/commit/2a006c4) |
| December 4, 2026 | Subscription Dashboard | Yagna | [14e868c](https://github.com/Ishita1327/FinPilotAI/commit/14e868c) |
| December 4, 2026 | Financial Risk Dashboard | Yagna | [88b51a6](https://github.com/Ishita1327/FinPilotAI/commit/88b51a6) |
| December 4, 2026 | Investment Dashboard | Yagna | [a6cb233](https://github.com/Ishita1327/FinPilotAI/commit/a6cb233) |
| December 4, 2026 | Document Intelligence Dashboard | Yagna | [b843065](https://github.com/Ishita1327/FinPilotAI/commit/b843065) |
| December 4, 2026 | Financial reports and exports | Yagna | [9a77ea4](https://github.com/Ishita1327/FinPilotAI/commit/9a77ea4) |
| December 4, 2026 | Report routing correction | Yagna | [7aaec7d](https://github.com/Ishita1327/FinPilotAI/commit/7aaec7d) |
| December 4, 2026 | End-to-end testing | Yagna | [2ecb712](https://github.com/Ishita1327/FinPilotAI/commit/2ecb712) |
| December 4, 2026 | Base project documentation | Yagna | [d0a33bb](https://github.com/Ishita1327/FinPilotAI/commit/d0a33bb) |
| December 4, 2026 | Application integration | Ishita | [PR #2](https://github.com/Ishita1327/FinPilotAI/pull/2) |
| December 4, 2026 | Ivory Editorial color scheme | Yagna | [e689c93](https://github.com/Ishita1327/FinPilotAI/commit/e689c93) |
| December 4, 2026 | Color scheme integration | Ishita | [PR #3](https://github.com/Ishita1327/FinPilotAI/pull/3) |
| December 4, 2026 (Eastern) | Financial Pulse and MCP integration | Yagna | [accf866](https://github.com/Ishita1327/FinPilotAI/commit/accf866) |
| December 4, 2026 (Eastern) | Regression and MCP evaluation: 49 tests passed | Yagna | Recorded local evaluation |
| December 5, 2026 (Eastern) | Gemini-powered Document RAG integrated into unified AI Chat | Yagna | Synthetic Gemini test and live document answer |
| December 5, 2026 (Eastern) | Post-integration regression evaluation: 49 tests passed in 6.808 seconds | Yagna | Recorded local evaluation |

The log summarizes recorded Git contributions,
not a complete measurement of individual effort.

For additional development history, see the
[GitHub Commit History](https://github.com/Ishita1327/FinPilotAI/commits/main/).

## Technical Challenges and Solutions

| Challenge | Resolution |
|---|---|
| Fragmented financial information | Consolidated analytical databases |
| Cloud dependencies | Snowflake-to-DuckDB migration |
| Numerical reliability | Deterministic SQL and validated analytical tools |
| Multiple financial domains | Unified six-agent orchestration |
| Unstructured PDF documents | Page extraction, chunking, BM25 retrieval, Gemini evidence selection and citation validation |
| Incomplete document extraction | Three pages flagged for review |
| Financial report routing issue | Corrected budget tool invocation |
| MCP dependency compatibility | Separate Python 3.12 environment |
| Financial Pulse differentiation | Resilience indicators and interactive savings simulation |

## Future Improvements

- Expand MCP tool coverage across additional financial agents.
- Integrate live banking and market data.
- Improve document extraction through OCR.
- Support broader natural-language financial questions.
- Introduce additional financial forecasting capabilities.
- Modernize the base Python environment.
- Perform additional security and deployment validation.

## Research Inspiration

FinPilotAI is inspired by FinRobot, an open-source
AI agent platform for financial applications.

References:

- [FinRobot](https://github.com/AI4Finance-Foundation/FinRobot)
- [Model Context Protocol Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [DuckDB Documentation](https://duckdb.org/docs/)
- [Streamlit Documentation](https://docs.streamlit.io/)

## Team

Academic AI Engineering Project — Group 9

- Ishita Sundriyal
- Yagna Patel

### Ishita Sundriyal — Contributions

- Initial project architecture and repository organization.
- Snowflake implementation and Kimball dimensional modeling.
- DuckDB migration and database engineering.
- Specialized financial agent development.
- Investment analytics and financial risk implementation.
- Document retrieval and RAG development.
- Unified multi-agent orchestration.
- Initial Streamlit application.
- Expense and budget dashboard implementation.
- Pull request review and integration.

### Yagna Patel — Contributions

- Personal finance exploratory data analysis.
- Transaction data cleaning and preparation.
- Interactive Gemini Expense Agent contribution.
- Subscription, risk and investment dashboards.
- Document Intelligence Dashboard.
- Financial report generation and exports.
- Report routing correction.
- End-to-end application testing.
- Ivory Editorial color scheme.
- Financial Pulse and financial resilience analytics.
- MCP client-server implementation.
- MCP integration testing and documentation.

Both team members contributed to the shared implementation.
The summaries reflect recorded development contributions.

## Disclaimer

FinPilotAI is an educational software prototype.
Its outputs are intended for demonstration and
informational purposes, not professional financial advice.
