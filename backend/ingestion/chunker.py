from typing import List, Dict
from config import (
    SECTION_CHUNK_MAX_CHARS,
    CHUNK_OVERLAP
)
from ingestion.pdf_extractor import get_full_text, get_page_number_for_char
from ingestion.section_detector import detect_sections


def split_text_with_overlap(text: str, chunk_size: int, overlap: int) -> List[str]:
    """
    Splits long text into chunks with overlap.
    Tries to split at sentence boundary (. ! ?) to avoid mid-sentence cuts.
    """
    chunks = []
    start  = 0

    while start < len(text):
        end = start + chunk_size

        if end >= len(text):
            chunks.append(text[start:].strip())
            break

        # Find nearest sentence boundary before end
        split_pos = end
        for i in range(end, max(start, end - 100), -1):
            if text[i] in ".!?":
                split_pos = i + 1
                break

        chunks.append(text[start:split_pos].strip())
        start = split_pos - overlap
        if start < 0:
            start = 0

    return [c for c in chunks if c]


def create_chunk(
    text: str,
    paper: str,
    year: int,
    section: str,
    page: int,
    chunk_index: int,
    source_type: str = "knowledge_base"
) -> Dict:
    """
    Creates a single chunk dict with text + metadata.
    """
    safe_paper   = paper.lower().replace(" ", "_")[:30]
    safe_section = section.lower().replace(" ", "_")[:20]
    chunk_id     = f"{safe_paper}_{safe_section}_chunk_{chunk_index}"

    return {
        "id"      : chunk_id,
        "text"    : text,
        "metadata": {
            "paper"      : paper,
            "year"       : year,
            "section"    : section,
            "page"       : page,
            "source_type": source_type,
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

    Step 1 → detect sections from full text
    Step 2 → chunk each section
             if section fits in SECTION_CHUNK_MAX_CHARS → one chunk
             if section too long → split with overlap
    """
    full_text         = get_full_text(pages)
    detected_sections = detect_sections(full_text)
    all_chunks        = []
    chunk_index       = 0

    for section_data in detected_sections:
        section    = section_data["section"]
        text       = section_data["text"]
        char_start = section_data["char_start"]

        if not text.strip():
            continue

        page = get_page_number_for_char(pages, char_start)

        if len(text) <= SECTION_CHUNK_MAX_CHARS:
            # Section fits in one chunk
            all_chunks.append(create_chunk(
                text        = text,
                paper       = paper_name,
                year        = year,
                section     = section,
                page        = page,
                chunk_index = chunk_index,
                source_type = source_type
            ))
            chunk_index += 1

        else:
            # Section too long → split with overlap
            for sub_text in split_text_with_overlap(text, SECTION_CHUNK_MAX_CHARS, CHUNK_OVERLAP):
                all_chunks.append(create_chunk(
                    text        = sub_text,
                    paper       = paper_name,
                    year        = year,
                    section     = section,
                    page        = page,
                    chunk_index = chunk_index,
                    source_type = source_type
                ))
                chunk_index += 1

    print(f"  📦 {paper_name}: {len(all_chunks)} chunks created")
    print(f"      → {len(detected_sections)} sections detected")

    return all_chunks
