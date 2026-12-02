# FinPilotAI Document RAG Agent

## Overview

The Document RAG Agent is the sixth specialized agent
in FinPilotAI. It retrieves evidence from financial PDF
documents and supports optional Gemini-based grounded
answers with validated source citations.

## Technology Stack

- Python
- pypdf 6.21.4
- DuckDB
- BM25 lexical retrieval
- Google Gemini API
- Python-based citation validation

No external vector database or embedding service is required.

## Architecture

User Question
    -> Document Selection
    -> BM25 Retrieval
    -> Relevant Document Chunks
    -> Optional Gemini Evidence Selection
    -> Citation Validation
    -> Document-Based Answer

Local retrieval is the default mode.

## Document Index

Database: data/database/finpilot_rag.duckdb

Schema: RAG

| Table | Rows |
|---|---:|
| DOCUMENTS | 4 |
| DOCUMENT_PAGES | 28 |
| DOCUMENT_CHUNKS | 68 |

The RAG database is separate from the financial
analytics database.

## Indexed Documents

| Document | Pages | Searchable Chunks |
|---|---:|---:|
| COL00067-271324.pdf | 22 | 59 |
| Credit_Card_Statement.pdf | 1 | 1 |
| Sample_Fee_Penalty_Box.pdf | 2 | 3 |
| sample_diversified_investment_statement.pdf | 3 | 5 |
| Total | 28 | 68 |

## PDF Extraction and Chunking

The indexing pipeline stores standard and layout-based
PDF text extraction.

Layout-based extraction is preferred when available.

Chunking configuration:

- Target chunk size: 220 words
- Target overlap: 40 words
- Minimum standard page text: 100 characters
- Original line boundaries preserved where possible

Three pages require further review:

- COL00067-271324.pdf, page 3
- COL00067-271324.pdf, page 21
- COL00067-271324.pdf, page 22

These pages are retained in the database but excluded
from searchable chunks.

OCR is not implemented in the current version.

## Retrieval Engine

The BM25 retrieval engine supports:

- Keyword-based document search
- Stop-word removal
- Term frequency and inverse document frequency
- Passage length normalization
- Document-specific filtering
- Configurable result limits
- Deterministic ranking
- No-match handling

Default BM25 parameters:

- K1 = 1.5
- B = 0.75
- Top K = 5

BM25 scores represent lexical relevance, not
answer confidence or probability.

## Gemini Integration

Gemini receives selected passages only when external
processing is explicitly enabled.

The agent uses extractive evidence selection rather
than unrestricted financial answer generation.

Safeguards include:

- Structured JSON response schema
- Existing chunk identifier validation
- Exact quotation validation after whitespace normalization
- Deterministic filename and page citations
- Maximum of three supporting quotations
- One retry after response-validation failure
- Rejection of repeatedly invalid responses
- Insufficient-evidence handling
- Instructions treating document content as untrusted data

These safeguards reduce but do not eliminate errors.

## Setup

Activate the project virtual environment and install
the dependencies:

    python -m pip install -r requirements.txt

Build the local document database:

    python src/pipelines/setup_rag_database.py

Run the retrieval engine:

    python src/pipelines/document_retrieval.py

Rebuilding replaces the local document index.
Do not rebuild while another process is using it.

## Running the Agent

Local document search:

    python src/agents/document_rag_agent.py

Document-specific local search:

    python src/agents/document_rag_agent.py --document Credit_Card_Statement.pdf

Synthetic Gemini integration test:

    python src/agents/document_rag_agent.py --test-gemini

The synthetic test uses fictional financial information
and does not transmit the indexed PDF passages.

External document processing requires explicit
authorization and document selection. Review privacy
and usage permissions before enabling it.

## Testing Results

| Test Group | Successful Checks or Scenarios |
|---|---:|
| Document index validation | 15/15 |
| BM25 retrieval execution | 9/9 |
| Offline agent validation | 15/15 |
| Retry mechanism validation | 5/5 |
| Final synthetic Gemini scenarios | 4/4 |
| Interactive local search | 5/5 |
| Total | 53/53 |

These totals include functional checks and execution
scenarios, not exclusively automated accuracy tests.

An earlier Gemini response-validation failure led to
the structured-output and bounded-retry improvements.

## Privacy and Security

- Local search does not send PDF text to Gemini.
- External processing is disabled by default.
- External answers require document selection.
- API credentials remain in the ignored .env file.
- Generated DuckDB databases are excluded from Git.
- Document permissions and privacy require review.

## Limitations

- BM25 is lexical retrieval, not semantic vector search.
- Three pages remain excluded pending review.
- Extracted financial table accuracy requires visual review.
- Citation validation confirms text exists in a passage,
  not that the quotation fully answers the question.
- Actual PDF answer accuracy has not been validated.
- Gemini can still return irrelevant or invalid responses.
- Prompt injection defenses are not a complete guarantee.
- Python 3.9 is past end of life and should be upgraded
  in a future compatibility update.
- The current agent does not provide financial advice.

## Development Status

Initial implementation and functional testing complete.

Further work includes document quality review, approved
real-document answer testing, multi-agent orchestration
and Streamlit integration.
