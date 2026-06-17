import os
from typing import List, Dict, Optional
from config import (
    DL_PAPERS_DIR,
    WRITING_GUIDES_DIR,
    PAPER_METADATA
)
from ingestion.pdf_extractor import extract_text_from_pdf
from ingestion.chunker import chunk_document
from ingestion.embedder import embed_chunks
from retrieval.chromadb_client import store_chunks, is_paper_ingested


def ingest_single_pdf(
    pdf_path: str,
    paper_name: str,
    year: int,
    source_type: str = "knowledge_base"
) -> List[Dict]:
    """
    Full ingestion pipeline for a single PDF:
    Extract → Chunk → Embed

    Returns embedded chunks ready for ChromaDB storage.
    """
    print(f"\n📄 Processing: {paper_name}")

    # Step 1 — Extract text
    print(f"  📖 Extracting text...")
    pages = extract_text_from_pdf(pdf_path)
    print(f"  ✅ Extracted {len(pages)} pages")

    # Step 2 — Chunk
    print(f"  ✂️  Chunking...")
    chunks = chunk_document(
        pages=pages,
        paper_name=paper_name,
        year=year,
        source_type=source_type
    )

    if not chunks:
        print(f"  ⚠️  No chunks created for: {paper_name}")
        return []

    # Step 3 — Embed
    embedded_chunks = embed_chunks(chunks)

    return embedded_chunks


def ingest_knowledge_base() -> None:
    """
    Ingests all 20 PDFs (15 DL papers + 5 writing guides)
    into ChromaDB.

    Skips already ingested papers to avoid duplicates.
    """
    print("\n🚀 Starting Knowledge Base Ingestion")
    print("=" * 50)

    all_dirs = [
        (DL_PAPERS_DIR, "DL Papers"),
        (WRITING_GUIDES_DIR, "Writing Guides")
    ]

    total_success = 0
    total_failed = 0
    total_chunks = 0
    failed_list = []

    for directory, label in all_dirs:
        print(f"\n📁 Processing {label} from: {directory}")

        if not os.path.exists(directory):
            print(f"  ❌ Directory not found: {directory}")
            print(f"  ℹ️  Run scripts/download_papers.py first")
            continue

        pdf_files = [f for f in os.listdir(directory) if f.endswith(".pdf")]

        if not pdf_files:
            print(f"  ⚠️  No PDFs found in {directory}")
            continue

        for filename in pdf_files:
            pdf_path = os.path.join(directory, filename)

            # Get metadata from config
            if filename not in PAPER_METADATA:
                print(f"  ⚠️  No metadata found for: {filename} — skipping")
                continue

            meta = PAPER_METADATA[filename]
            paper_name = meta["paper"]
            year = meta["year"]

            # Skip if already ingested
            if is_paper_ingested(paper_name):
                print(f"  ✅ Already ingested: {paper_name} — skipping")
                total_success += 1
                continue

            try:
                # Run ingestion pipeline
                embedded_chunks = ingest_single_pdf(
                    pdf_path=pdf_path,
                    paper_name=paper_name,
                    year=year,
                    source_type="knowledge_base"
                )

                if embedded_chunks:
                    # Store in ChromaDB
                    store_chunks(embedded_chunks)
                    total_chunks += len(embedded_chunks)
                    total_success += 1
                    print(f"  ✅ Stored {len(embedded_chunks)} chunks: {paper_name}")
                else:
                    total_failed += 1
                    failed_list.append(paper_name)

            except Exception as e:
                print(f"  ❌ Failed: {paper_name} → {e}")
                total_failed += 1
                failed_list.append(paper_name)

    # Summary
    print("\n" + "=" * 50)
    print(f"✅ Success:      {total_success}/20 papers")
    print(f"❌ Failed:       {total_failed}/20 papers")
    print(f"📦 Total chunks: {total_chunks}")

    if failed_list:
        print("\n⚠️  Failed papers:")
        for name in failed_list:
            print(f"   - {name}")

    print("\n✅ Knowledge base ingestion complete!\n")


def ingest_user_upload(
    pdf_path: str,
    session_id: str
) -> List[Dict]:
    """
    Ingests a user uploaded draft PDF.
    Stored temporarily — tagged with session_id.
    Not part of permanent knowledge base.

    Returns embedded chunks for temporary session storage.
    """
    print(f"\n📤 Processing user upload for session: {session_id}")

    embedded_chunks = ingest_single_pdf(
        pdf_path=pdf_path,
        paper_name=f"User Draft ({session_id})",
        year=2024,
        source_type="user_upload"
    )

    # Tag all chunks with session_id for later cleanup
    for chunk in embedded_chunks:
        chunk["metadata"]["session_id"] = session_id

    print(f"  ✅ User upload processed: {len(embedded_chunks)} chunks")
    return embedded_chunks