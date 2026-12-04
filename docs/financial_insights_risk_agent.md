# Financial Insights & Risk Agent

## Status

Implemented and functionally validated.

This is FinPilotAI's fourth specialized AI agent.

## Purpose

Analyze historical personal financial performance,
cash flow deficits, spending anomalies, and budget risk.

## Implementation Files

- src/agents/financial_insights_risk_agent.py
- src/agents/budget_risk_tools.py
- src/pipelines/financial_risk_analytics.py

## Approved Tools

| Tool | Purpose |
|---|---|
| monthly_health | Historical financial health metrics |
| cash_flow_deficits | Identify negative cash flow months |
| spending_anomalies | Detect unusually high spending |
| budget_risk | Identify configured budget violations |

## Architecture

Gemini selects an approved tool from a fixed allowlist.

Python validates tool parameters.

DuckDB performs historical financial calculations.

Python displays exact calculated financial values.

Gemini provides qualitative financial explanations.

Budget risk reuses the existing Budget Planning Agent
and uses deterministic explanations.

## Financial Calculation Rules

- Income: sum of positive signed transaction amounts.
- Expenses: absolute sum of negative signed amounts.
- Net cash flow: income minus expenses.
- Savings rate: net cash flow divided by income times 100.
- Expense-to-income ratio: expenses divided by income times 100.
- Spending anomaly: expenses exceed twice the historical monthly average.
- Cash flow deficit: expenses exceed income.
- Potential transfers are excluded.
- Ratios are unavailable when income is zero.

## Budget Risk

Uses the local config/budget_limits.json configuration.

Only configured categories are included in budget totals.

Individual category violations are reported even when
the combined budget has money remaining.

Synthetic budget datasets are kept separate from the
personal transaction dataset.

## Validated Results

### July 2019

- Income: $4,500.00
- Expenses: $2,551.12
- Net cash flow: $1,948.88
- Savings rate: 43.31%
- Expense-to-income ratio: 56.69%
- Cash flow status: SURPLUS
- Spending anomaly: No

### June 2019

- Income: $4,000.00
- Expenses: $10,912.38
- Net cash flow: -$6,912.38
- Savings rate: -172.81%
- Expense-to-income ratio: 272.81%
- Cash flow status: DEFICIT
- Spending anomaly: Yes

### Historical Spending Anomalies

- May 2018: $10,507.56
- June 2019: $10,912.38
- Historical average monthly expenses: $3,002.02

### July 2019 Budget Risk

Using the tested example budget limits:

- Configured categories: 3
- Categories over budget: 1
- Unbudgeted spending categories: 12
- Groceries overspending: $30.54
- Combined budget: $1,700.00
- Combined spending: $1,611.18
- Combined remaining: $88.82
- Budget utilization: 94.78%

## Testing

| Test group | Successful checks/scenarios |
|---|---:|
| Financial risk analytics | 18/18 |
| Core agent functionality | 13/13 |
| Initial Gemini routing | 1/1 |
| Initial conversational scenarios | 7/7 |
| Budget risk integration | 15/15 |
| Final conversational scenarios | 6/6 |
| Total | 60/60 |

These are cumulative terminal-based checks and
conversational scenarios, including regression checks.
They are not 60 independent automated unit tests.

## Running the Agent

From the project root with the virtual environment active:

    python src/agents/financial_insights_risk_agent.py

Test Gemini routing:

    python src/agents/financial_insights_risk_agent.py --test-gemini

## Example Questions

- How was my financial health in July 2019?
- Which months did I spend more than I earned?
- Which months had unusually high spending?
- What was my budget risk in July 2019?
- Which budget categories exceeded their limits in July 2019?

## Limitations

- Historical indicators are not financial risk predictions.
- Savings rate does not represent a verified savings balance.
- Cash flow surplus does not establish overall wealth.
- Anomaly detection uses a simple retrospective threshold.
- Absence of an anomaly does not establish financial normality.
- Gemini explanations may contain qualitative wording errors.
- Current configured budget limits are applied retrospectively.
- Missing historical data is not interpreted as zero spending.
- Gemini receives user questions and selected financial metrics
  through its external API.
- Python 3.9 produces end-of-life dependency warnings.
- Multi-agent orchestration and dashboard integration are pending.

## Team Compatibility

No additional database tables or Python dependencies are required.

Each teammate recreates an independent local DuckDB database
using the existing reproducible database setup.

Each teammate uses their own Gemini API key.
