import re
from typing import List, Dict, Optional


# ── Section Keyword Map ───────────────────────────────────────────────────────

SECTION_KEYWORDS = {
    "abstract": [
        "abstract", "summary", "overview", "synopsis"
    ],
    "introduction": [
        "introduction", "intro", "background", "motivation",
        "problem statement", "problem formulation",
        "research problem", "research motivation", "context",
        "preliminaries", "scope", "objective", "objectives",
        "research objective", "contribution", "contributions",
        "our contribution", "main contribution", "paper organization",
        "organization of this paper", "rest of the paper"
    ],
    "related_work": [
        "related work", "literature review", "prior work",
        "previous work", "state of the art", "existing work",
        "related research", "survey", "prior art",
        "existing approaches", "existing methods",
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
        "proposed architecture", "system overview",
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
        "final remarks", "closing remarks",
        "discussion", "discussions", "future work",
        "future directions", "limitations", "limitation",
        "open problems", "open issues",
        "conclusion and future work", "summary and conclusion",
        "conclusion and discussion", "remarks",
        "broader impact", "societal impact",
        "ethical considerations", "impact"
    ],
}

SKIP_KEYWORDS = [
    "references", "bibliography", "acknowledgement",
    "acknowledgements", "acknowledgment", "appendix",
    "supplementary", "supplemental", "supplementary material",
    "author contributions", "funding", "conflicts of interest"
]

SECTION_ORDER = [
    "abstract",
    "introduction",
    "related_work",
    "methodology",
    "experiments",
    "conclusion"
]


# ── Header Detection ──────────────────────────────────────────────────────────

def is_section_header(line: str) -> Optional[str]:
    """
    Priority 1 — Exact match
    Priority 2 — Fuzzy keyword match
    Returns section name, "skip", or None
    """
    cleaned = line.strip().lower()

    # Remove numbering like "1.", "2.", "III.", "1.1"
    cleaned = re.sub(r'^[\d]+[\.\d]*\s*', '', cleaned)
    cleaned = re.sub(r'^[ivxlcdm]+\.\s*', '', cleaned)
    cleaned = cleaned.strip()

    if not cleaned or len(cleaned) > 80:
        return None

    for skip in SKIP_KEYWORDS:
        if skip in cleaned:
            return "skip"

    # Priority 1 — Exact match
    for section, keywords in SECTION_KEYWORDS.items():
        if cleaned in keywords:
            return section

    # Priority 2 — Fuzzy keyword match
    for section, keywords in SECTION_KEYWORDS.items():
        for keyword in keywords:
            if keyword in cleaned:
                return section

    return None


# ── Main Section Detection ────────────────────────────────────────────────────

def detect_sections(full_text: str) -> List[Dict]:
    """
    Returns:
    [
        {
            "section"   : "methodology",
            "text"      : "...",
            "char_start": 0,
            "char_end"  : 500
        },
        ...
    ]
    """
    lines           = full_text.split('\n')
    sections        = []
    current_section = None
    current_text    = []
    current_start   = 0
    char_pos        = 0

    for line in lines:
        line_length = len(line) + 1
        detected    = is_section_header(line)

        if detected == "skip":
            if current_text:
                sections.append(_make_section(
                    current_section or "unknown",
                    current_text,
                    current_start,
                    char_pos
                ))
            break

        elif detected and detected != current_section:
            if current_text:
                sections.append(_make_section(
                    current_section or "unknown",
                    current_text,
                    current_start,
                    char_pos
                ))
            current_section = detected
            current_text    = []
            current_start   = char_pos

        else:
            current_text.append(line)

        char_pos += line_length

    # Save last section
    if current_text:
        sections.append(_make_section(
            current_section or "unknown",
            current_text,
            current_start,
            char_pos
        ))

    return _infer_missing_sections(sections)


# ── Helpers ───────────────────────────────────────────────────────────────────

def _make_section(
    section: str,
    text_lines: List[str],
    char_start: int,
    char_end: int
) -> Dict:
    return {
        "section"   : section,
        "text"      : "\n".join(text_lines).strip(),
        "char_start": char_start,
        "char_end"  : char_end
    }


def _infer_missing_sections(sections: List[Dict]) -> List[Dict]:
    for i, section in enumerate(sections):
        if section["section"] != "unknown":
            continue

        prev = sections[i - 1]["section"] if i > 0 else None
        nxt  = sections[i + 1]["section"] if i < len(sections) - 1 else None

        if prev in SECTION_ORDER and nxt in SECTION_ORDER:
            prev_idx = SECTION_ORDER.index(prev)
            next_idx = SECTION_ORDER.index(nxt)
            if next_idx - prev_idx == 2:
                sections[i]["section"] = f"{SECTION_ORDER[prev_idx + 1]} (inferred)"

        elif prev is None and nxt in SECTION_ORDER:
            next_idx = SECTION_ORDER.index(nxt)
            if next_idx <= 1:
                sections[i]["section"] = "abstract (inferred)"

    return sections