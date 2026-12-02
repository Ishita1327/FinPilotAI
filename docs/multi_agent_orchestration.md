# FinPilotAI Multi-Agent Orchestration

## Overview

The central orchestrator provides a unified interface to six
specialized financial agents and 21 approved tools.

## Architecture

User Question
-> Local Intent Router
-> Parameter Validation
-> Specialized Agent
-> Approved Financial Tool
-> DuckDB
-> Deterministic Answer Formatter

## Supported Agents

- Expense Analysis
- Budget Planning
- Subscription Analysis
- Financial Insights and Risk
- Investment Analysis
- Document RAG

## Local Execution

The local orchestrator does not require a Gemini API key.
It performs supported financial queries without external
API requests.

Run the unified assistant:

    python src/orchestration/orchestrator.py

Run the automated tests:

    python -m unittest discover -s tests -p "test_*.py" -v

## Validation

- 16 automated test methods passed.
- Execution checks covered all 21 approved tools.
- All six agents were tested without creating a Gemini client.
- Known financial results were verified.
- Unsupported questions and invalid parameters were rejected.

## Limitations

Local routing supports predefined question patterns rather
than unrestricted natural language.

Each question is routed to one specialized agent.

Document retrieval returns potentially relevant PDF pages.
Retrieval scores are not answer-confidence percentages.

Financial results use historical demonstration datasets.
Investment valuations are not live market valuations.

Optional Gemini-assisted orchestration is a future enhancement.
No automatic external API fallback is enabled.

## UI Integration

The ask() and execute_route() functions provide reusable
interfaces for the Streamlit application.

