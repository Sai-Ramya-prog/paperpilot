from typing import List, Dict, Optional
from ingestion.embedder import embed_query
from retrieval.chromadb_client import query_collection
from config import TOP_K_RESULTS


def retrieve(
    query: str,
    top_k: int = TOP_K_RESULTS,
    filter_section: Optional[str] = None,
    session_id: Optional[str] = None,
    has_user_upload: bool = False
) -> List[Dict]:
    """
    Main retrieval function.

    Retrieves relevant chunks for a given query.

    Strategy:
    - If user has uploaded a draft → retrieve from both
      knowledge base AND user upload
    - Otherwise → retrieve from knowledge base only

    Args:
        query           : user query string
        top_k           : number of results to return
        filter_section  : optional section filter
        session_id      : session id for user upload retrieval
        has_user_upload : whether user has uploaded a draft

    Returns:
        List of top_k most relevant chunks with metadata + scores
    """

    # Step 1 — Embed the query
    query_embedding = embed_query(query)

    if has_user_upload and session_id:
        # Retrieve from both sources and merge
        return retrieve_from_both(
            query_embedding=query_embedding,
            session_id=session_id,
            top_k=top_k,
            filter_section=filter_section
        )
    else:
        # Retrieve from knowledge base only
        return retrieve_from_knowledge_base(
            query_embedding=query_embedding,
            top_k=top_k,
            filter_section=filter_section
        )


def retrieve_from_knowledge_base(
    query_embedding: List[float],
    top_k: int = TOP_K_RESULTS,
    filter_section: Optional[str] = None
) -> List[Dict]:
    """
    Retrieves chunks from permanent knowledge base only.
    (15 DL papers + 5 writing guides)
    """
    results = query_collection(
        query_embedding=query_embedding,
        top_k=top_k,
        filter_section=filter_section,
        filter_source="knowledge_base"
    )

    return results


def retrieve_from_user_upload(
    query_embedding: List[float],
    session_id: str,
    top_k: int = TOP_K_RESULTS
) -> List[Dict]:
    """
    Retrieves chunks from user uploaded draft only.
    Filtered by session_id.
    """
    results = query_collection(
        query_embedding=query_embedding,
        top_k=top_k,
        filter_source="user_upload",
        session_id=session_id
    )

    return results


def retrieve_from_both(
    query_embedding: List[float],
    session_id: str,
    top_k: int = TOP_K_RESULTS,
    filter_section: Optional[str] = None
) -> List[Dict]:
    """
    Retrieves from both knowledge base and user upload.
    Merges and re-ranks results by score.

    Allocates:
    - 60% of top_k from knowledge base
    - 40% of top_k from user upload
    Then merges and re-ranks by score.
    """
    kb_top_k = max(1, int(top_k * 0.6))    # 3 from knowledge base
    user_top_k = max(1, int(top_k * 0.4))  # 2 from user upload

    # Retrieve from knowledge base
    kb_results = query_collection(
        query_embedding=query_embedding,
        top_k=kb_top_k,
        filter_section=filter_section,
        filter_source="knowledge_base"
    )

    # Retrieve from user upload
    user_results = query_collection(
        query_embedding=query_embedding,
        top_k=user_top_k,
        filter_source="user_upload",
        session_id=session_id
    )

    # Tag source for prompt builder
    for r in kb_results:
        r["source"] = "knowledge_base"

    for r in user_results:
        r["source"] = "user_upload"

    # Merge and re-rank by score
    merged = kb_results + user_results
    merged.sort(key=lambda x: x["score"], reverse=True)

    return merged[:top_k]


def filter_low_quality_results(
    results: List[Dict],
    min_score: float = 0.45
) -> List[Dict]:
    """
    Filters out chunks with similarity score below threshold.
    Prevents irrelevant context from being sent to LLM.

    min_score 0.45 is a good threshold for BGE models:
    - score > 0.7  → very relevant
    - score > 0.5  → relevant
    - score > 0.45 → marginally relevant
    - score < 0.45 → likely irrelevant
    """
    filtered = [r for r in results if r["score"] >= min_score]

    if not filtered:
        # If nothing passes threshold return top 2 anyway
        # So LLM always has some context to work with
        return results[:2]

    return filtered


def retrieve_and_filter(
    query: str,
    top_k: int = TOP_K_RESULTS,
    filter_section: Optional[str] = None,
    session_id: Optional[str] = None,
    has_user_upload: bool = False,
    min_score: float = 0.45
) -> List[Dict]:
    """
    Convenience function that combines retrieve + filter.
    This is what chat_handler.py will call directly.

    Returns filtered, ranked list of relevant chunks.
    """
    results = retrieve(
        query=query,
        top_k=top_k,
        filter_section=filter_section,
        session_id=session_id,
        has_user_upload=has_user_upload
    )

    filtered = filter_low_quality_results(
        results=results,
        min_score=min_score
    )

    print(f"  🔍 Retrieved {len(results)} chunks → {len(filtered)} after filtering")
    for r in filtered:
        print(f"      [{r['score']:.2f}] {r['metadata']['paper']} — {r['metadata']['section']}")

    return filtered