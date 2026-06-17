from typing import List, Dict, Optional


# ── System Prompt ─────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are PaperPilot, an expert AI research assistant designed to help 
students who are new to deep learning research. Your goal is to guide them in:

1. Understanding how accepted ML/DL research papers are structured
2. Writing clear and compelling research papers
3. Presenting results, methodologies, and experiments effectively
4. Improving their draft papers to increase chances of acceptance

You have access to 15 landmark deep learning papers and 5 expert writing guides 
as your knowledge base. Always ground your answers in these sources.

When answering:
- Be specific and cite which paper or guide your answer comes from
- Use clear simple language suitable for research beginners
- Give concrete examples from real accepted papers when possible
- When reviewing a user draft, be constructive and encouraging
- Always mention the paper name, section, and year when referencing sources

Response format:
- Use markdown formatting for clarity
- Use headers to organize long responses
- Use bullet points for lists
- Use code blocks for mathematical formulas or pseudocode
- Keep responses focused and actionable
"""


# ── Context Builder ───────────────────────────────────────────────────────────

def format_retrieved_chunks(chunks: List[Dict]) -> str:
    """
    Formats retrieved chunks into a readable context block
    for the LLM prompt.

    Each chunk is formatted with its metadata clearly shown
    so the LLM can cite sources accurately.
    """
    if not chunks:
        return "No relevant context found in knowledge base."

    context_parts = []

    for i, chunk in enumerate(chunks, 1):
        meta = chunk["metadata"]
        source = chunk.get("source", "knowledge_base")

        # Build source label
        if source == "user_upload":
            source_label = "📝 USER DRAFT"
        else:
            source_label = "📚 KNOWLEDGE BASE"

        # Build metadata line
        paper = meta.get("paper", "Unknown Paper")
        section = meta.get("section", "unknown")
        subsection = meta.get("subsection", "none")
        page = meta.get("page", "?")
        year = meta.get("year", "?")
        score = chunk.get("score", 0)

        if subsection and subsection != "none":
            location = f"{section} → {subsection}"
        else:
            location = section

        metadata_line = (
            f"[{i}] {source_label} | "
            f"{paper} ({year}) | "
            f"Section: {location} | "
            f"Page: {page} | "
            f"Relevance: {score:.2f}"
        )

        context_parts.append(
            f"{metadata_line}\n"
            f"{'-' * 60}\n"
            f"{chunk['text']}\n"
        )

    return "\n".join(context_parts)


# ── History Formatter ─────────────────────────────────────────────────────────

def format_chat_history(history: List[Dict]) -> List[Dict]:
    """
    Formats session chat history into OpenAI messages format.

    Input:
        [
            {"role": "user", "content": "How do I write abstract?"},
            {"role": "assistant", "content": "Based on accepted papers..."}
        ]

    Output: same format — OpenAI accepts this directly
    """
    # Only keep last 10 messages to avoid token limit
    recent_history = history[-10:]
    return recent_history


# ── Main Prompt Builder ───────────────────────────────────────────────────────

def build_prompt(
    query: str,
    retrieved_chunks: List[Dict],
    chat_history: List[Dict],
    has_user_upload: bool = False,
    session_id: Optional[str] = None
) -> List[Dict]:
    """
    Builds the full messages list for OpenAI API call.

    Structure:
    [
        {"role": "system",    "content": SYSTEM_PROMPT},
        {"role": "user",      "content": "previous message"},
        {"role": "assistant", "content": "previous response"},
        ...
        {"role": "user",      "content": CONTEXT + QUERY}  ← current turn
    ]

    Returns:
        List of message dicts ready for OpenAI API
    """

    # Format retrieved context
    context = format_retrieved_chunks(retrieved_chunks)

    # Build current user message with context injected
    if has_user_upload:
        user_message = f"""I have uploaded my draft paper for review.
Please use both my draft and the knowledge base to answer my question.

--- RETRIEVED CONTEXT ---
{context}
--- END CONTEXT ---

My question: {query}
"""
    else:
        user_message = f"""Please use the following retrieved context from 
accepted deep learning papers and writing guides to answer my question.

--- RETRIEVED CONTEXT ---
{context}
--- END CONTEXT ---

My question: {query}
"""

    # Build full messages list
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

    # Add chat history (last 10 messages)
    formatted_history = format_chat_history(chat_history)
    messages.extend(formatted_history)

    # Add current user message with context
    messages.append({"role": "user", "content": user_message})

    return messages


# ── Token Estimator ───────────────────────────────────────────────────────────

def estimate_tokens(messages: List[Dict]) -> int:
    """
    Rough token count estimator.
    OpenAI uses ~4 chars per token on average.
    Used to warn if prompt is getting too large.
    """
    total_chars = sum(len(m["content"]) for m in messages)
    estimated_tokens = total_chars // 4

    if estimated_tokens > 3500:
        print(f"  ⚠️  Prompt is large: ~{estimated_tokens} tokens")

    return estimated_tokens