from openai import OpenAI
from typing import Dict, List
from config import (
    OPENAI_API_KEY,
    GPT_MODEL,
    MAX_TOKENS
)
from retrieval.retriever import retrieve_and_filter
from retrieval.prompt_builder import build_prompt, estimate_tokens
from chat.session_manager import (
    get_history,
    add_message,
    has_user_upload
)


# ── OpenAI client ─────────────────────────────────────────────────────────────
client = OpenAI(api_key=OPENAI_API_KEY)


# ── Main Chat Handler ─────────────────────────────────────────────────────────

async def handle_chat(
    query: str,
    session_id: str
) -> Dict:
    """
    Main chat handler — orchestrates full RAG pipeline
    for every user message.

    Flow:
    1. Get session history
    2. Retrieve relevant chunks
    3. Build prompt
    4. Call OpenAI GPT
    5. Save to history
    6. Return response

    Returns:
    {
        "response"  : "GPT answer text",
        "sources"   : [...],   ← chunks used for answer
        "session_id": "..."
    }
    """

    print(f"\n💬 Query: {query[:80]}...")
    print(f"   Session: {session_id}")

    # Step 1 — Get session history
    history = get_history(session_id)
    upload_flag = has_user_upload(session_id)

    # Step 2 — Retrieve relevant chunks
    print(f"  🔍 Retrieving context...")
    retrieved_chunks = retrieve_and_filter(
        query=query,
        session_id=session_id,
        has_user_upload=upload_flag
    )

    # Step 3 — Build prompt
    print(f"  📝 Building prompt...")
    messages = build_prompt(
        query=query,
        retrieved_chunks=retrieved_chunks,
        chat_history=history,
        has_user_upload=upload_flag,
        session_id=session_id
    )

    # Estimate tokens
    estimated_tokens = estimate_tokens(messages)
    print(f"  🔢 Estimated tokens: ~{estimated_tokens}")

    # Step 4 — Call OpenAI GPT
    print(f"  🤖 Calling {GPT_MODEL}...")
    response_text = call_openai(messages)

    # Step 5 — Save to history
    # Only save role + content (not timestamp — added by session manager)
    add_message(session_id, "user", query)
    add_message(session_id, "assistant", response_text)

    # Step 6 — Build sources list for frontend
    sources = build_sources_list(retrieved_chunks)

    print(f"  ✅ Response ready ({len(response_text)} chars)")

    return {
        "response"  : response_text,
        "sources"   : sources,
        "session_id": session_id
    }


# ── OpenAI Call ───────────────────────────────────────────────────────────────

def call_openai(messages: List[Dict]) -> str:
    """
    Calls OpenAI GPT API with built messages.
    Returns response text.
    """
    try:
        response = client.chat.completions.create(
            model=GPT_MODEL,
            messages=messages,
            max_tokens=MAX_TOKENS,
            temperature=0.3,      # low temp for factual research guidance
            top_p=0.9
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        print(f"  ❌ OpenAI API error: {e}")
        raise RuntimeError(f"OpenAI API call failed: {e}")


# ── Sources Builder ───────────────────────────────────────────────────────────

def build_sources_list(chunks: List[Dict]) -> List[Dict]:
    """
    Builds a clean sources list from retrieved chunks.
    Sent to frontend to display source citations.

    Returns:
    [
        {
            "paper"     : "Attention Is All You Need",
            "year"      : 2017,
            "section"   : "methodology",
            "subsection": "Positional Encoding",
            "page"      : 6,
            "score"     : 0.92,
            "source"    : "knowledge_base"
        },
        ...
    ]
    """
    sources = []

    for chunk in chunks:
        meta = chunk["metadata"]
        sources.append({
            "paper"     : meta.get("paper", "Unknown"),
            "year"      : meta.get("year", "?"),
            "section"   : meta.get("section", "unknown"),
            "subsection": meta.get("subsection", "none"),
            "page"      : meta.get("page", "?"),
            "score"     : chunk.get("score", 0),
            "source"    : chunk.get("source", "knowledge_base")
        })

    return sources


# ── Title Generator ───────────────────────────────────────────────────────────

async def generate_session_title(first_message: str) -> str:
    """
    Generates a short title for the chat session
    based on the first message.
    Displayed in the sidebar like ChatGPT.

    Example:
    "How do I write a methodology section?" 
    → "Methodology Writing Guide"
    """
    try:
        response = client.chat.completions.create(
            model=GPT_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Generate a very short title (max 5 words) "
                        "for a research assistance chat based on this "
                        "first message. Return only the title, nothing else."
                    )
                },
                {
                    "role": "user",
                    "content": first_message
                }
            ],
            max_tokens=20,
            temperature=0.5
        )

        return response.choices[0].message.content.strip()

    except Exception:
        # Fallback title if API call fails
        return "New Research Chat"