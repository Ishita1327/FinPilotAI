"""
FinPilotAI local BM25 document retrieval engine.

Searches indexed financial PDF passages without
external APIs or additional dependencies.
"""

import math
import re
from collections import Counter
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = (
    ROOT / "data" / "database" / "finpilot_rag.duckdb"
)

K1 = 1.5
B = 0.75

STOP_WORDS = set("""
a an the is are was were be been being
what which who how where when why
do does did can could would should
my me i you your we our
of in on at to for from with by
and or it its this that these those
please tell show about
""".split())


def tokenize(text):
    tokens = re.findall(
        r"[a-z0-9]+(?:[.,][0-9]+)*",
        text.lower()
    )

    return [
        token for token in tokens
        if token not in STOP_WORDS
    ]


def get_connection():
    if not DATABASE_PATH.exists():
        raise FileNotFoundError(
            "RAG database not found. Run "
            "python src/pipelines/setup_rag_database.py"
        )

    return duckdb.connect(
        str(DATABASE_PATH),
        read_only=True
    )


def list_documents():
    conn = get_connection()

    try:
        rows = conn.execute("""
            SELECT
                d.filename,
                d.total_pages,
                COUNT(c.chunk_id) AS chunks
            FROM RAG.DOCUMENTS d
            LEFT JOIN RAG.DOCUMENT_PAGES p
                ON d.document_id = p.document_id
            LEFT JOIN RAG.DOCUMENT_CHUNKS c
                ON p.page_id = c.page_id
            GROUP BY d.filename, d.total_pages
            ORDER BY d.filename
        """).fetchall()

        return [
            {
                "filename": filename,
                "total_pages": pages,
                "chunks": chunks
            }
            for filename, pages, chunks in rows
        ]

    finally:
        conn.close()


def load_chunks(filename=None):
    conn = get_connection()

    try:
        rows = conn.execute("""
            SELECT
                c.chunk_id,
                d.filename,
                p.page_number,
                c.chunk_number,
                c.chunk_text,
                c.word_count
            FROM RAG.DOCUMENT_CHUNKS c
            JOIN RAG.DOCUMENT_PAGES p
                ON c.page_id = p.page_id
            JOIN RAG.DOCUMENTS d
                ON p.document_id = d.document_id
            WHERE p.extraction_status = 'text_available'
                AND (
                    ? IS NULL
                    OR LOWER(d.filename) = LOWER(?)
                )
            ORDER BY d.filename,
                     p.page_number,
                     c.chunk_number
        """, [filename, filename]).fetchall()

        keys = [
            "chunk_id",
            "filename",
            "page_number",
            "chunk_number",
            "chunk_text",
            "word_count"
        ]

        return [dict(zip(keys, row)) for row in rows]

    finally:
        conn.close()


def search_documents(query, top_k=5, filename=None):

    if not isinstance(query, str) or not query.strip():
        raise ValueError("A search query is required.")

    if len(query) > 2000:
        raise ValueError("Search query is too long.")

    if type(top_k) is not int or not 1 <= top_k <= 20:
        raise ValueError("top_k must be between 1 and 20.")

    if filename is not None:
        if not isinstance(filename, str) or not filename.strip():
            raise ValueError("Invalid filename.")

        filename = filename.strip()

    query_terms = set(tokenize(query))

    if not query_terms:
        return []

    chunks = load_chunks(filename)

    if not chunks:
        return []

    tokenized = [
        tokenize(chunk["chunk_text"])
        for chunk in chunks
    ]

    frequencies = [
        Counter(tokens)
        for tokens in tokenized
    ]

    document_frequency = Counter()

    for tokens in tokenized:
        document_frequency.update(set(tokens))

    total_chunks = len(chunks)

    average_length = (
        sum(len(tokens) for tokens in tokenized)
        / total_chunks
    )

    if average_length == 0:
        return []

    results = []

    for chunk, tokens, counts in zip(
        chunks, tokenized, frequencies
    ):
        score = 0.0
        matched_terms = []

        for term in sorted(query_terms):
            frequency = counts.get(term, 0)

            if frequency == 0:
                continue

            matched_terms.append(term)

            df = document_frequency[term]

            idf = math.log(
                1 + (total_chunks - df + 0.5)
                / (df + 0.5)
            )

            denominator = frequency + K1 * (
                1 - B + B * len(tokens) / average_length
            )

            score += idf * (
                frequency * (K1 + 1)
            ) / denominator

        if score > 0:
            result = dict(chunk)

            result["score"] = score
            result["matched_terms"] = matched_terms

            results.append(result)

    results.sort(
        key=lambda item: (
            -item["score"],
            item["filename"],
            item["page_number"],
            item["chunk_number"]
        )
    )

    return results[:top_k]


if __name__ == "__main__":

    print("\nFINPILOTAI DOCUMENT RETRIEVAL")
    print("=" * 60)

    for document in list_documents():
        print(
            document["filename"],
            "| Pages:", document["total_pages"],
            "| Chunks:", document["chunks"]
        )

    print("\nPASS: Local retrieval engine ready")
