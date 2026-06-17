import re
from typing import List, Dict, Optional


# ── Section Keyword Map ───────────────────────────────────────────────────────

SECTION_KEYWORDS = {
    "abstract": [
        "abstract", "summary", "overview", "synopsis"
    ],

    "introduction": [
        "introduction", "intro", "background", "motivation",
        "problem statement", "problem formulation", "overview",
        "research problem", "research motivation", "context",
        "preliminaries", "scope", "objective", "objectives",
        "research objective", "contribution", "contributions",
        "our contribution", "main contribution", "paper organization",
        "organization of this paper", "rest of the paper"
    ],

    "related_work": [
        "related work", "literature review", "prior work",
        "previous work", "background", "state of the art",
        "existing work", "related research", "survey",
        "prior art", "existing approaches", "existing methods",
        "comparable work", "previous approaches", "recent work",
        "previous studies", "earlier work", "relevant work",
        "related studies", "prior studies"
    ],

    "methodology": [
        "methodology", "method", "methods", "approach",
        "proposed method", "proposed approach", "our approach",
        "our method", "model", "architecture", "framework",
        "system design", "proposed framework", "proposed model",
        "technical approach", "algorithm", "formulation",
        "problem formulation", "mathematical formulation",
        "model architecture", "network architecture", "design",
        "proposed architecture", "system overview", "approach overview",
        "theoretical background", "model description",
        "implementation details", "technical details",
        "our model", "our framework", "our system"
    ],

    "experiments": [
        "experiments", "experiment", "experimental",
        "experimental setup", "experimental results",
        "evaluation", "evaluations", "empirical evaluation",
        "empirical study", "empirical analysis",
        "results", "result", "findings",
        "performance evaluation", "performance analysis",
        "quantitative evaluation", "qualitative evaluation",
        "benchmark", "benchmarks", "benchmarking",
        "ablation", "ablation study", "ablation analysis",
        "comparison", "comparisons", "comparative study",
        "baseline", "baselines", "dataset", "datasets",
        "training details", "implementation", "setup",
        "quantitative results", "qualitative results",
        "main results", "numerical results"
    ],

    "conclusion": [
        "conclusion", "conclusions", "concluding remarks",
        "summary", "final remarks", "closing remarks",
        "discussion", "discussions", "future work",
        "future directions", "limitations", "limitation",
        "open problems", "open issues",
        "conclusion and future work", "summary and conclusion",
        "conclusion and discussion", "remarks",
        "takeaways", "key takeaways", "insights",
        "broader impact", "societal impact",
        "ethical considerations", "impact"
    ],
}

# ── Sections to skip ──────────────────────────────────────────────────────────

SKIP_KEYWORDS = [
    "references", "bibliography", "acknowledgement",
    "acknowledgements", "acknowledgment", "appendix",
    "supplementary", "supplemental", "supplementary material",
    "author contributions", "funding", "conflicts of interest"
]

# ── Section order for position-based inference ────────────────────────────

SECTION_ORDER = [
    "abstract",
    "introduction",
    "related_work",
    "methodology",
    "experiments",
    "conclusion"
]

def is_section_header(line: str) -> Optional[str]:
    """
    Priority 1 — Exact match
    Priority 2 — Fuzzy keyword match
    Returns section name or None
    """
    cleaned = line.strip().lower()

    # Remove numbering like "1.", "2.", "III.", "1.1" from start
    cleaned = re.sub(r'^[\d]+[\.\d]*\s*', '', cleaned)
    cleaned = re.sub(r'^[ivxlcdm]+\.\s*', '', cleaned)  # roman numerals
    cleaned = cleaned.strip()

    if not cleaned or len(cleaned) > 80:  # headers are short
        return None

    # Check skip sections first
    for skip in SKIP_KEYWORDS:
        if skip in cleaned:
            return "skip"

    # Priority 1 — Exact match
    for section, keywords in SECTION_KEYWORDS.items():
        if cleaned in keywords:
            return section

    # Priority 2 — Fuzzy keyword match (contains)
    for section, keywords in SECTION_KEYWORDS.items():
        for keyword in keywords:
            if keyword in cleaned:
                return section

    return None


def detect_subsection(line: str) -> Optional[str]:
    """
    Detects subsection headers like:
    "3.1 Positional Encoding", "4.2 Training Details"
    Returns subsection title or None
    """
    cleaned = line.strip()
    # Match patterns like "3.1 Something" or "A.1 Something"
    match = re.match(r'^[\d]+\.[\d]+\s+(.+)$', cleaned)
    if match:
        return match.group(1).strip()

    match = re.match(r'^[A-Z]\.[\d]+\s+(.+)$', cleaned)
    if match:
        return match.group(1).strip()

    return None


def detect_sections(full_text: str) -> List[Dict]:
    """
    Main section detection function.

    Returns list of detected sections:
    [
        {
            "section": "abstract",
            "subsection": None,
            "text": "...",
            "char_start": 0,
            "char_end": 500
        },
        ...
    ]
    """
    lines = full_text.split('\n')
    sections = []
    current_section = None
    current_subsection = None
    current_text = []
    current_start = 0
    char_pos = 0

    for line in lines:
        line_length = len(line) + 1  # +1 for newline

        detected = is_section_header(line)

        if detected == "skip":
            # Save current section and stop processing
            if current_section and current_text:
                sections.append({
                    "section": current_section,
                    "subsection": current_subsection,
                    "text": "\n".join(current_text).strip(),
                    "char_start": current_start,
                    "char_end": char_pos
                })
            break  # stop at references/appendix

        elif detected and detected != current_section:
            # Save previous section
            if current_section and current_text:
                sections.append({
                    "section": current_section,
                    "subsection": current_subsection,
                    "text": "\n".join(current_text).strip(),
                    "char_start": current_start,
                    "char_end": char_pos
                })

            # Start new section
            current_section = detected
            current_subsection = None
            current_text = []
            current_start = char_pos

        else:
            # Check for subsection header
            subsection = detect_subsection(line)
            if subsection:
                current_subsection = subsection
            else:
                if current_section:
                    current_text.append(line)

        char_pos += line_length

    # Save last section
    if current_section and current_text:
        sections.append({
            "section": current_section,
            "subsection": current_subsection,
            "text": "\n".join(current_text).strip(),
            "char_start": current_start,
            "char_end": char_pos
        })

    # Priority 3 — Position based inference for unknown sections
    sections = infer_missing_sections(sections, full_text)

    return sections


def infer_missing_sections(sections: List[Dict], full_text: str) -> List[Dict]:
    """
    Priority 3 — Position based inference.
    If a section is missing, infer it based on surrounding sections.
    """
    detected_names = [s["section"] for s in sections]

    for i, section in enumerate(sections):
        if section["section"] == "unknown":
            prev_section = sections[i - 1]["section"] if i > 0 else None
            next_section = sections[i + 1]["section"] if i < len(sections) - 1 else None

            # Infer based on position in SECTION_ORDER
            if prev_section in SECTION_ORDER and next_section in SECTION_ORDER:
                prev_idx = SECTION_ORDER.index(prev_section)
                next_idx = SECTION_ORDER.index(next_section)

                if next_idx - prev_idx == 2:
                    # Exactly one section missing between them
                    inferred = SECTION_ORDER[prev_idx + 1]
                    sections[i]["section"] = f"{inferred} (inferred)"

    return sections


def get_undetected_text(full_text: str, sections: List[Dict]) -> List[Dict]:
    """
    Returns text regions that were NOT covered by any detected section.
    These will be handled by fallback chunking.
    """
    covered_ranges = [(s["char_start"], s["char_end"]) for s in sections]
    total_length = len(full_text)

    undetected = []
    prev_end = 0

    for start, end in sorted(covered_ranges):
        if prev_end < start:
            undetected.append({
                "text": full_text[prev_end:start].strip(),
                "char_start": prev_end,
                "char_end": start
            })
        prev_end = end

    if prev_end < total_length:
        undetected.append({
            "text": full_text[prev_end:].strip(),
            "char_start": prev_end,
            "char_end": total_length
        })

    return [u for u in undetected if u["text"]]  # remove empty