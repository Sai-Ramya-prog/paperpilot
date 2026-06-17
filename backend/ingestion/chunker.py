from typing import List, Dict, Optional
from config import (
    SECTION_CHUNK_MAX_CHARS,
    FALLBACK_CHUNK_SIZE,
    CHUNK_OVERLAP
)
from ingestion.pdf_extractor import get_page_number_for_char
from ingestion.section_detector import (
    detect_sections,
    get_undetected_text
)


def split_text_with_overlap(
    text: str,
    chunk_size: int = FALLBACK_CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP
) -> List[str]:
    """
    Splits a long text into chunks with overlap.
    Used for:
    - Sections longer than SECTION_CHUNK_MAX_CHARS
    - Fallback chunking for undetected regions
    """
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size

        if end >= len(text):
            chunks.append(text[start:].strip())
            break

        # Try to split at sentence boundary (. ! ?)
        split_pos = find_sentence_boundary(text, start, end)
        chunks.append(text[start:split_pos].strip())
        start = split_pos - overlap  # move back by overlap

        if start < 0:
            start = 0

    return [c for c in chunks if c]  # remove empty chunks


def find_sentence_boundary(text: str, start: int, end: int) -> int:
    """
    Finds the nearest sentence boundary (. ! ?) before end position.
    Prevents chunks from cutting mid-sentence.
    """
    # Look back from end to find . ! ?
    for i in range(end, max(start, end - 100), -1):
        if text[i] in ".!?":
            return i + 1

    # No boundary found → hard cut at end
    return end


def create_chunk(
    text: str,
    paper: str,
    year: int,
    section: str,
    subsection: Optional[str],
    page: int,
    chunk_index: int,
    source_type: str = "knowledge_base"
) -> Dict:
    """
    Creates a single chunk dict with text + metadata.
    """
    # Generate unique chunk id
    safe_paper = paper.lower().replace(" ", "_")[:30]
    safe_section = section.lower().replace(" ", "_")[:20]
    chunk_id = f"{safe_paper}_{safe_section}_chunk_{chunk_index}"

    return {
        "id": chunk_id,
        "text": text,
        "metadata": {
            "paper": paper,
            "year": year,
            "section": section,
            "subsection": subsection if subsection else "none",
            "page": page,
            "source_type": source_type,  # "knowledge_base" or "user_upload"
            "chunk_index": chunk_index
        }
    }


def chunk_document(
    pages: List[Dict],
    paper_name: str,
    year: int,
    source_type: str = "knowledge_base"
) -> List[Dict]:
    """
    Main chunking function.
    Orchestrates hybrid chunking:

    Priority 1 → Section-based chunking
    Priority 2 → Split large sections with overlap
    Priority 3 → Fallback 800 char chunking for undetected regions

    Returns list of chunk dicts ready for embedding.
    """
    from ingestion.pdf_extractor import get_full_text

    full_text = get_full_text(pages)
    all_chunks = []
    chunk_index = 0

    # ── Step 1: Detect sections ───────────────────────────────────────────────
    detected_sections = detect_sections(full_text)

    # ── Step 2: Chunk detected sections ──────────────────────────────────────
    for section_data in detected_sections:
        section = section_data["section"]
        subsection = section_data["subsection"]
        text = section_data["text"]
        char_start = section_data["char_start"]

        if not text.strip():
            continue

        # Get page number for this section
        page = get_page_number_for_char(pages, char_start)

        if len(text) <= SECTION_CHUNK_MAX_CHARS:
            # Section fits in one chunk
            chunk = create_chunk(
                text=text,
                paper=paper_name,
                year=year,
                section=section,
                subsection=subsection,
                page=page,
                chunk_index=chunk_index,
                source_type=source_type
            )
            all_chunks.append(chunk)
            chunk_index += 1

        else:
            # Section too long → split with overlap
            sub_chunks = split_text_with_overlap(
                text=text,
                chunk_size=SECTION_CHUNK_MAX_CHARS,
                overlap=CHUNK_OVERLAP
            )

            for sub_text in sub_chunks:
                chunk = create_chunk(
                    text=sub_text,
                    paper=paper_name,
                    year=year,
                    section=section,
                    subsection=subsection,
                    page=page,
                    chunk_index=chunk_index,
                    source_type=source_type
                )
                all_chunks.append(chunk)
                chunk_index += 1

    # ── Step 3: Fallback chunking for undetected regions ─────────────────────
    undetected_regions = get_undetected_text(full_text, detected_sections)

    for region in undetected_regions:
        text = region["text"]
        char_start = region["char_start"]

        if not text.strip():
            continue

        page = get_page_number_for_char(pages, char_start)

        fallback_chunks = split_text_with_overlap(
            text=text,
            chunk_size=FALLBACK_CHUNK_SIZE,
            overlap=CHUNK_OVERLAP
        )

        for sub_text in fallback_chunks:
            chunk = create_chunk(
                text=sub_text,
                paper=paper_name,
                year=year,
                section="unknown",
                subsection=None,
                page=page,
                chunk_index=chunk_index,
                source_type=source_type
            )
            all_chunks.append(chunk)
            chunk_index += 1

    print(f"  📦 {paper_name}: {len(all_chunks)} chunks created")
    print(f"      → {len(detected_sections)} sections detected")
    print(f"      → {len(undetected_regions)} undetected regions (fallback)")

    return all_chunks