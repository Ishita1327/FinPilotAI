import hashlib
import io
import os
import tempfile
from pathlib import Path

import duckdb
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[2]
DOCUMENT_DIR = ROOT / "data" / "sample_documents"
DATABASE_PATH = ROOT / "data" / "database" / "finpilot_rag.duckdb"

CHUNK_WORDS = 220
OVERLAP_WORDS = 40
MIN_PAGE_CHARACTERS = 100


def chunk_text(text, target_words=CHUNK_WORDS,
               overlap_words=OVERLAP_WORDS):

    if target_words <= 0:
        raise ValueError("Invalid chunk size")

    if not 0 <= overlap_words < target_words:
        raise ValueError("Invalid overlap size")

    lines = text.splitlines()
    chunks = []
    start = 0

    while start < len(lines):
        end = start
        words = 0

        while end < len(lines):
            count = len(lines[end].split())

            if end > start and words + count > target_words:
                break

            words += count
            end += 1

        passage = "\n".join(lines[start:end]).strip("\n")

        if passage.strip():
            chunks.append(passage)

        if end == len(lines):
            break

        next_start = end
        overlap = 0

        while next_start > start + 1:
            count = len(lines[next_start - 1].split())

            if overlap + count > overlap_words:
                break

            overlap += count
            next_start -= 1

        start = next_start

    return chunks


def create_tables(conn):

    conn.execute("CREATE SCHEMA RAG")

    conn.execute("""
        CREATE TABLE RAG.DOCUMENTS (
            document_id VARCHAR PRIMARY KEY,
            filename VARCHAR NOT NULL UNIQUE,
            file_hash VARCHAR NOT NULL,
            total_pages INTEGER NOT NULL,
            indexed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.execute("""
        CREATE TABLE RAG.DOCUMENT_PAGES (
            page_id VARCHAR PRIMARY KEY,
            document_id VARCHAR NOT NULL
                REFERENCES RAG.DOCUMENTS(document_id),
            page_number INTEGER NOT NULL,
            standard_text VARCHAR NOT NULL,
            layout_text VARCHAR NOT NULL,
            extraction_status VARCHAR NOT NULL,
            extraction_mode VARCHAR NOT NULL,
            UNIQUE(document_id, page_number)
        )
    """)

    conn.execute("""
        CREATE TABLE RAG.DOCUMENT_CHUNKS (
            chunk_id VARCHAR PRIMARY KEY,
            page_id VARCHAR NOT NULL
                REFERENCES RAG.DOCUMENT_PAGES(page_id),
            chunk_number INTEGER NOT NULL,
            chunk_text VARCHAR NOT NULL,
            word_count INTEGER NOT NULL,
            UNIQUE(page_id, chunk_number)
        )
    """)


def index_documents(conn, pdfs):

    stats = {
        "documents": 0,
        "pages": 0,
        "searchable_pages": 0,
        "review_pages": 0,
        "chunks": 0
    }

    for pdf in pdfs:

        content = pdf.read_bytes()
        file_hash = hashlib.sha256(content).hexdigest()

        document_id = "DOC_" + hashlib.sha256(
            pdf.name.encode("utf-8")
        ).hexdigest()[:16]

        reader = PdfReader(io.BytesIO(content))

        if reader.is_encrypted:
            raise ValueError(
                f"Encrypted PDF requires review: {pdf.name}"
            )

        conn.execute("""
            INSERT INTO RAG.DOCUMENTS (
                document_id, filename,
                file_hash, total_pages
            )
            VALUES (?, ?, ?, ?)
        """, [
            document_id,
            pdf.name,
            file_hash,
            len(reader.pages)
        ])

        stats["documents"] += 1
        document_chunks = 0

        print("\nDocument:", pdf.name)

        for page_number, page in enumerate(reader.pages, 1):

            standard = (page.extract_text() or "").strip()

            layout = (
                page.extract_text(extraction_mode="layout")
                or ""
            ).strip("\n")

            page_id = f"{document_id}_P{page_number:03d}"

            if layout.strip():
                selected_text = layout
                extraction_mode = "layout"
            else:
                selected_text = standard
                extraction_mode = "standard"

            if len(standard) < MIN_PAGE_CHARACTERS:
                status = "review_required"
                stats["review_pages"] += 1
            else:
                status = "text_available"
                stats["searchable_pages"] += 1

            conn.execute("""
                INSERT INTO RAG.DOCUMENT_PAGES
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, [
                page_id,
                document_id,
                page_number,
                standard,
                layout,
                status,
                extraction_mode
            ])

            stats["pages"] += 1

            if status == "review_required":
                print(
                    f"  Page {page_number}: "
                    "REVIEW REQUIRED - not chunked"
                )
                continue

            chunks = chunk_text(selected_text)

            for number, passage in enumerate(chunks, 1):

                chunk_id = f"{page_id}_C{number:03d}"

                conn.execute("""
                    INSERT INTO RAG.DOCUMENT_CHUNKS
                    VALUES (?, ?, ?, ?, ?)
                """, [
                    chunk_id,
                    page_id,
                    number,
                    passage,
                    len(passage.split())
                ])

                stats["chunks"] += 1
                document_chunks += 1

            print(
                f"  Page {page_number}: "
                f"{len(chunks)} searchable chunks"
            )

        print("Document chunks:", document_chunks)

    return stats


def build_index():

    pdfs = sorted(
        p for p in DOCUMENT_DIR.iterdir()
        if p.is_file() and p.suffix.lower() == ".pdf"
    )

    if not pdfs:
        raise FileNotFoundError("No sample PDFs found")

    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with tempfile.TemporaryDirectory(
        prefix="rag_build_",
        dir=str(DATABASE_PATH.parent)
    ) as temporary:

        temporary_db = Path(temporary) / "finpilot_rag.duckdb"

        conn = duckdb.connect(str(temporary_db))

        try:
            conn.execute("BEGIN TRANSACTION")

            create_tables(conn)
            stats = index_documents(conn, pdfs)

            if stats["chunks"] == 0:
                raise RuntimeError("No searchable chunks created")

            conn.execute("COMMIT")

        except Exception:
            conn.execute("ROLLBACK")
            raise

        finally:
            conn.close()

        os.replace(temporary_db, DATABASE_PATH)

    print("\n" + "=" * 65)
    print("DOCUMENT INDEX SUMMARY")
    print("=" * 65)

    for key, value in stats.items():
        print(f"{key}: {value}")

    print("\nDatabase:", DATABASE_PATH)
    print("PASS: Document RAG database created")

    return stats


if __name__ == "__main__":
    build_index()
