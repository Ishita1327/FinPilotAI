# FinPilotAI

**Multi-Agent AI-Powered Personal Finance Intelligence**

FinPilotAI is a research-inspired financial assistant designed to simplify personal finance management and support informed financial decisions. Inspired by FinRobot, it combines specialized AI agents, deterministic financial analytics and natural language interaction to deliver data-grounded insights rather than relying on an LLM alone for numerical calculations.

## Project objectives

- Automate expense analysis, budget planning and subscription tracking.
- Extend financial intelligence to investment analysis, cash flow and risk assessment.
- Reduce numerical hallucinations by grounding responses in structured data and approved analytical tools.
- Provide a unified, interactive financial dashboard and conversational interface.

## Features and development status

| Component | Function | Status |
| --- | --- | --- |
| Expense Analysis Agent | Spending summaries, category breakdowns and expense anomalies | Implemented; DuckDB retesting pending |
| Budget Planning Agent | Budget comparisons and spending recommendations | Implemented; DuckDB retesting pending |
| Subscription Analysis Agent | Recurring payment candidates and subscription spending | Implemented; DuckDB retesting pending |
| Financial Insights & Risk Agent | Cash flow, financial trends and risk indicators | In development |
| Investment Analysis Agent | Portfolio and historical market analysis | Planned / in development |
| Document RAG Agent | Retrieval-grounded financial document question answering | Planned |
| Orchestrator | Route questions to appropriate specialized agents | Planned |
| Streamlit dashboard | Unified chat and financial visualizations | Planned |
| DuckDB migration | Replace the original Snowflake analytical backend | In progress |

## System architecture

The following diagram represents the target architecture; the orchestration, document retrieval and UI layers are not yet confirmed complete.

```mermaid
flowchart TD
    U[User] --> UI[Streamlit dashboard]
    UI --> O[Agent orchestrator]
    O --> A[Specialized financial agents]
    O --> R[Document RAG agent]
    A --> G[Google Gemini: tool selection]
    G --> T[Approved Python analytical tools]
    T --> D[(DuckDB)]
    C[Cleaned and synthetic CSV datasets] --> D
    D --> T
    T --> S[Gemini: grounded response]
    F[Financial documents] --> R
    R --> S
    S --> UI
```

### How it works

1. The user submits a natural language financial question.
2. The orchestrator selects the relevant specialized agent (target workflow).
3. Gemini selects an approved analytical tool and supplies its parameters.
4. Python and SQL retrieve data and perform deterministic calculations.
5. Gemini interprets the calculated results and generates a grounded explanation.
6. The dashboard presents the answer and relevant visualizations (target workflow).

## Technology stack

| Technology | Purpose |
| --- | --- |
| Python | Agent development and backend logic |
| Google Gemini API | Natural language understanding, tool selection and response generation |
| DuckDB | Embedded analytical database and SQL execution; migration in progress |
| Snowflake | Original analytical backend used for initial development |
| Pandas | Data preprocessing and local CSV analysis |
| Streamlit | Planned open-source dashboard and chat interface |
| RAG | Planned document retrieval and grounded question answering |
| Git / GitHub | Version control and team collaboration |

DuckDB and Streamlit can run locally without a paid database or hosting subscription. Gemini remains an external API dependency.

## Data sources

- Kaggle personal finance dataset and its cleaned transaction CSV.
- Historical stock price CSV files for eight companies.
- Synthetic budget and cash flow datasets.
- Synthetic investment trades and portfolio holdings.
- Financial documents for the planned RAG component.

The transaction data includes dates, descriptions, categories, amounts, transaction types and derived transfer/subscription candidate flags. Subscription candidates are indicators, not proof of active subscriptions.

## Repository structure

```text
FinPilotAI/
├── app/                         # Application / planned UI
├── config/                      # Local configuration
├── data/
│   ├── raw/                     # Source datasets
│   └── processed/               # Cleaned datasets
├── docs/                        # Project documentation
├── notebooks/                   # Data exploration and preprocessing
├── sql/                         # Database and analytics SQL
├── src/
│   ├── agents/
│   │   ├── expense_analysis_agent.py
│   │   ├── budget_planning_agent.py
│   │   └── subscription_analysis_agent.py
│   └── pipelines/               # Database connections and analytical tools
├── tests/                       # Testing resources
├── .gitignore
├── requirements.txt
└── README.md
```

Local datasets and configuration files may not be tracked in Git. The structure above reflects the previously observed project layout, not a verified current remote checkout.

## Getting started

### Prerequisites

- Python 3 and Git
- Google Gemini API key
- Access to the approved project datasets

### Clone and prepare the environment

```bash
git clone https://github.com/Ishita1327/FinPilotAI.git
cd FinPilotAI
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

For Windows PowerShell, activate with `.venv\Scripts\Activate.ps1` instead.

### Configure the application

Create a local `.env` file in the project root and configure the Gemini API key using the environment variable expected by the agent code. Never commit credentials or share API keys between teammates.

For DuckDB migration and dashboard development, install the additional dependencies if they are not already listed in `requirements.txt`:

```bash
python -m pip install duckdb pandas streamlit
```

### Database migration and local execution

The original agents were developed against Snowflake. The project is transitioning to DuckDB to remove dependence on cloud warehouse trial access.

The migration uses the existing cleaned CSV at `data/processed/personal_transactions_cleaned.csv` to reconstruct the transaction table locally. Other datasets and SQL views will be restored as needed. Both teammates will build their own local database from the same approved datasets and shared initialization code.

Database initialization, SQL compatibility changes and end-to-end execution instructions will be finalized after migration testing. Installing DuckDB alone does not make the existing Snowflake agents runnable against it. The Streamlit launch command will be added when the application entry point is implemented.

## Example questions

- How much did I spend on groceries in July 2019?
- Which expense categories exceeded my budget?
- Which recurring payments should I review?
- How did my monthly income and expenses change?
- How is my investment portfolio performing? (planned)

## Testing and evaluation

The project evaluates whether tool-grounded responses improve numerical accuracy and reliability compared with direct LLM responses. Planned evaluation includes calculation correctness, tool selection accuracy, response grounding and latency. Previously tested Snowflake results will serve as regression references during the DuckDB migration; new results must be verified before claiming equivalence.

## Collaboration and security

- Use separate Git branches for feature development and review changes before merging.
- Keep `.env`, API keys, private financial records and local database files out of Git.
- Share approved datasets securely and use reproducible database setup scripts.
- Treat financial outputs as informational, not professional financial advice.

## Research inspiration

FinPilotAI is inspired by **FinRobot: An Open-Source AI Agent Platform for Financial Applications using Large Language Models** and adapts the specialized-agent and tool-grounded approach to personal finance.

Reference: https://github.com/AI4Finance-Foundation/FinRobot

## Team

Developed by Ishita and Yagna as an academic group project.

Repository: https://github.com/Ishita1327/FinPilotAI

