import fitz  # PyMuPDF
import os
from typing import List, Dict


def extract_text_from_pdf(pdf_path: str) -> List[Dict]:
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    pages = []

    try:
        doc = fitz.open(pdf_path)

        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text("text")

            # Clean text
            text = clean_text(text)

            if text.strip():  # skip empty pages
                pages.append({
                    "page": page_num + 1,  # 1-indexed
                    "text": text
                })

        doc.close()

    except Exception as e:
        raise RuntimeError(f"Failed to extract PDF: {pdf_path} → {e}")

    return pages


def clean_text(text: str) -> str:
    import re

    # Remove hyphenation at line breaks (e.g., "trans-\nformer" → "transformer")
    text = re.sub(r'-\n(\w)', r'\1', text)

    # Replace multiple newlines with single newline
    text = re.sub(r'\n{3,}', '\n\n', text)

    # Replace multiple spaces with single space
    text = re.sub(r' {2,}', ' ', text)

    # Remove non-printable characters except newlines and tabs
    text = re.sub(r'[^\x20-\x7E\n\t]', '', text)

    return text.strip()


def get_full_text(pages: List[Dict]) -> str:
    return "\n".join([p["text"] for p in pages])


def get_page_number_for_char(pages: List[Dict], char_index: int) -> int:
    current_index = 0

    for page in pages:
        page_length = len(page["text"]) + 1  # +1 for the \n join
        if current_index + page_length > char_index:
            return page["page"]
        current_index += page_length

    return pages[-1]["page"]  # fallback to last page
