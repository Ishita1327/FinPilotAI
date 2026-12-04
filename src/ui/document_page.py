"""Local financial document intelligence dashboard."""

from pathlib import Path

import duckdb
import pandas as pd
import streamlit as st

from orchestrator import ask


ROOT = Path(__file__).resolve().parents[2]

DATABASE = (
    ROOT / "data/database/finpilot_rag.duckdb"
)

DOCUMENT_FOLDER = (
    ROOT / "data/sample_documents"
)


def document_statistics():

    conn = duckdb.connect(
        str(DATABASE),
        read_only=True
    )

    try:

        row = conn.execute("""
            SELECT
                (SELECT COUNT(*) FROM RAG.DOCUMENTS),
                (SELECT COUNT(*) FROM RAG.DOCUMENT_PAGES),
                (SELECT COUNT(DISTINCT page_id)
                 FROM RAG.DOCUMENT_CHUNKS),
                (SELECT COUNT(*) FROM RAG.DOCUMENT_CHUNKS)
        """).fetchone()

        return {
            "documents": row[0],
            "pages": row[1],
            "searchable_pages": row[2],
            "chunks": row[3],
            "review_pages": row[1] - row[2]
        }

    finally:
        conn.close()


def document_library():

    conn = duckdb.connect(
        str(DATABASE),
        read_only=True
    )

    try:

        return conn.execute("""
            SELECT
                d.filename AS "Document",
                d.total_pages AS "Pages",
                COUNT(DISTINCT CASE
                    WHEN c.chunk_id IS NOT NULL
                    THEN p.page_id
                END) AS "Searchable Pages",
                COUNT(c.chunk_id) AS "Chunks"
            FROM RAG.DOCUMENTS d
            LEFT JOIN RAG.DOCUMENT_PAGES p
                ON d.document_id = p.document_id
            LEFT JOIN RAG.DOCUMENT_CHUNKS c
                ON p.page_id = c.page_id
            GROUP BY
                d.document_id,
                d.filename,
                d.total_pages
            ORDER BY d.filename
        """).df()

    finally:
        conn.close()


def pages_requiring_review():

    conn = duckdb.connect(
        str(DATABASE),
        read_only=True
    )

    try:

        return conn.execute("""
            SELECT
                d.filename AS "Document",
                p.page_number AS "Page",
                p.extraction_status AS "Status",
                p.extraction_mode AS "Extraction Mode"
            FROM RAG.DOCUMENT_PAGES p
            JOIN RAG.DOCUMENTS d
                ON p.document_id = d.document_id
            WHERE NOT EXISTS (
                SELECT 1
                FROM RAG.DOCUMENT_CHUNKS c
                WHERE c.page_id = p.page_id
            )
            ORDER BY d.filename, p.page_number
        """).df()

    finally:
        conn.close()


def document_page():

    st.title("Document Intelligence")

    st.caption(
        "Search indexed financial documents "
        "and inspect source evidence locally."
    )

    if not DATABASE.is_file():

        st.error(
            "Document index is missing. Run "
            "src/pipelines/setup_rag_database.py."
        )

        return

    stats = document_statistics()

    a, b, c, d = st.columns(4)

    a.metric(
        "Indexed Documents",
        stats["documents"]
    )

    b.metric(
        "Total Pages",
        stats["pages"]
    )

    c.metric(
        "Searchable Pages",
        stats["searchable_pages"]
    )

    d.metric(
        "Searchable Chunks",
        stats["chunks"]
    )

    st.divider()

    library = document_library()

    st.subheader("Document Library")

    st.dataframe(
        library,
        hide_index=True,
        width="stretch"
    )

    filenames = library["Document"].tolist()

    if not filenames:

        st.info("No indexed documents available.")
        return

    st.divider()

    st.subheader("Document Search")

    selected = st.selectbox(
        "Search within",
        ["All documents"] + filenames,
        key="document_filter"
    )

    query = st.text_input(
        "Ask a question about your documents",
        placeholder="What is the payment due date?",
        max_chars=500,
        key="document_query"
    )

    if st.button(
        "Search Documents",
        type="primary",
        key="document_search"
    ):

        if not query.strip():

            st.warning("Enter a document search question.")

        else:

            try:

                if selected == "All documents":

                    result = ask(
                        "Search documents for "
                        + query.strip()
                    )

                else:

                    result = ask(
                        query.strip(),
                        filename=selected
                    )

                st.session_state["document_result"] = {
                    "query": query.strip(),
                    "filename": selected,
                    "result": result
                }

            except Exception as exc:

                st.session_state.pop(
                    "document_result", None
                )

                st.error(
                    "Document search failed: "
                    + str(exc)
                )

    saved = st.session_state.get(
        "document_result"
    )

    if (
        saved
        and saved["query"] == query.strip()
        and saved["filename"] == selected
    ):

        result = saved["result"]

        data = result.get("data") or {}

        matches = data.get("matches") or []

        if data.get("status") == "no_matches":

            st.info(
                "No matching document evidence found."
            )

        elif matches:

            st.success(
                f"{len(matches)} matching "
                "document passages retrieved."
            )

            st.subheader("Retrieved Answer")

            with st.container(border=True):

                st.text(result["answer"])

            st.subheader("Source Evidence")

            st.dataframe(
                pd.DataFrame(matches),
                hide_index=True,
                width="stretch"
            )

            st.caption(
                "Source references identify the "
                "retrieved document passages. "
                "Verify important information against "
                "the original PDF."
            )

        else:

            st.info(
                result.get(
                    "answer",
                    "No document evidence available."
                )
            )

        st.caption(
            "Agent: "
            + str(
                result.get("agent_name")
                or "Document RAG Agent"
            )
        )

        st.caption(
            "Retrieval method: BM25 local text search"
        )

    st.divider()

    st.subheader("Original PDF Documents")

    download_name = st.selectbox(
        "Select original document",
        filenames,
        key="document_download"
    )

    pdf_path = (
        DOCUMENT_FOLDER / download_name
    ).resolve()

    if (
        pdf_path.parent == DOCUMENT_FOLDER.resolve()
        and pdf_path.suffix.lower() == ".pdf"
        and pdf_path.is_file()
    ):

        st.download_button(
            "Download Original PDF",
            data=pdf_path.read_bytes(),
            file_name=download_name,
            mime="application/pdf"
        )

    else:

        st.warning(
            "Original PDF is unavailable locally."
        )

    st.divider()

    st.subheader("Document Extraction Quality")

    coverage = (
        stats["searchable_pages"] / stats["pages"]
        if stats["pages"] else 0
    )

    left, right = st.columns(2)

    left.metric(
        "Searchable Coverage",
        f"{coverage * 100:.2f}%"
    )

    right.metric(
        "Pages Requiring Review",
        stats["review_pages"]
    )

    st.progress(coverage)

    if stats["review_pages"]:

        st.warning(
            f'{stats["review_pages"]} pages '
            "are not searchable and require review."
        )

        st.dataframe(
            pages_requiring_review(),
            hide_index=True,
            width="stretch"
        )

    else:

        st.success(
            "Every indexed page has searchable text."
        )

    st.divider()

    st.subheader("Document RAG Agent")

    st.caption(
        "Local DuckDB | BM25 retrieval | "
        "Source-grounded document analysis"
    )

    st.info(
        "Document search retrieves existing text. "
        "It cannot reliably answer questions about "
        "unindexed pages or missing information."
    )

    st.caption(
        "Read-only demonstration environment. "
        "No document content is sent to an external API "
        "by the local retrieval workflow."
    )
