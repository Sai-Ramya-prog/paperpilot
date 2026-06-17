import chromadb
from chromadb.config import Settings
from typing import List, Dict, Optional
from config import (
    CHROMA_DB_PATH,
    CHROMA_COLLECTION_NAME,
    TOP_K_RESULTS
)
import os

print("Current Working Directory:", os.getcwd())
print("CHROMA_DB_PATH:", CHROMA_DB_PATH)

# ── Initialize ChromaDB client once at module level ───────────────────────────
print(f"  🔄 Connecting to ChromaDB at: {CHROMA_DB_PATH}")
client = chromadb.PersistentClient(
    path=CHROMA_DB_PATH,
    settings=Settings(anonymized_telemetry=False)
)

collection = client.get_or_create_collection(
    name=CHROMA_COLLECTION_NAME,
    metadata={"hnsw:space": "cosine"}  # use cosine similarity
)
print("Collections:", client.list_collections())
print("Collection Count:", collection.count())
print(f"  ✅ ChromaDB connected — collection: {CHROMA_COLLECTION_NAME}")


# ── Store ─────────────────────────────────────────────────────────────────────

def store_chunks(chunks: List[Dict]) -> None:
    """
    Stores embedded chunks into ChromaDB collection.

    Each chunk must have:
    - id
    - text
    - embedding
    - metadata
    """
    if not chunks:
        return

    ids = []
    documents = []
    embeddings = []
    metadatas = []

    for chunk in chunks:
        ids.append(chunk["id"])
        documents.append(chunk["text"])
        embeddings.append(chunk["embedding"])
        metadatas.append(chunk["metadata"])

    # ChromaDB upsert — safe to re-run, won't duplicate
    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print(f"  ✅ Stored {len(chunks)} chunks in ChromaDB")


# ── Query ─────────────────────────────────────────────────────────────────────

def query_collection(
    query_embedding: List[float],
    top_k: int = TOP_K_RESULTS,
    filter_section: Optional[str] = None,
    filter_source: Optional[str] = None,
    session_id: Optional[str] = None
) -> List[Dict]:
    """
    Queries ChromaDB for most similar chunks.

    Args:
        query_embedding : embedded user query vector
        top_k          : number of results to return
        filter_section : optional filter by section name
        filter_source  : optional filter by source_type
                         ("knowledge_base" or "user_upload")
        session_id     : optional filter by session_id
                         (for user uploaded drafts)

    Returns:
        List of result dicts with text + metadata + similarity score
    """

    # Build optional where filter
    where_filter = build_where_filter(
        filter_section=filter_section,
        filter_source=filter_source,
        session_id=session_id
    )

    query_params = {
        "query_embeddings": [query_embedding],
        "n_results": top_k,
        "include": ["documents", "metadatas", "distances"]
    }

    if where_filter:
        query_params["where"] = where_filter

    results = collection.query(**query_params)

    return format_results(results)


def build_where_filter(
    filter_section: Optional[str] = None,
    filter_source: Optional[str] = None,
    session_id: Optional[str] = None
) -> Optional[Dict]:
    """
    Builds ChromaDB where filter dict.
    Combines multiple filters with $and operator.
    """
    conditions = []

    if filter_section:
        conditions.append({"section": {"$eq": filter_section}})

    if filter_source:
        conditions.append({"source_type": {"$eq": filter_source}})

    if session_id:
        conditions.append({"session_id": {"$eq": session_id}})

    if not conditions:
        return None

    if len(conditions) == 1:
        return conditions[0]

    return {"$and": conditions}


def format_results(results: Dict) -> List[Dict]:
    """
    Formats raw ChromaDB results into clean list of dicts.

    Returns:
    [
        {
            "text": "...",
            "metadata": {...},
            "score": 0.92      ← similarity score (1.0 = perfect match)
        },
        ...
    ]
    """
    formatted = []

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    for doc, meta, distance in zip(documents, metadatas, distances):
        # ChromaDB cosine distance → similarity score
        # distance 0 = identical, distance 2 = opposite
        # score = 1 - (distance / 2) maps to [0, 1]
        score = round(1 - (distance / 2), 4)

        formatted.append({
            "text": doc,
            "metadata": meta,
            "score": score
        })

    # Sort by score descending
    formatted.sort(key=lambda x: x["score"], reverse=True)

    return formatted


# ── Check ─────────────────────────────────────────────────────────────────────

def is_paper_ingested(paper_name: str) -> bool:
    """
    Checks if a paper is already ingested in ChromaDB.
    Prevents duplicate ingestion.
    """
    results = collection.get(
        where={"paper": {"$eq": paper_name}},
        limit=1
    )
    return len(results["ids"]) > 0


# ── Delete ────────────────────────────────────────────────────────────────────

def delete_session_chunks(session_id: str) -> None:
    """
    Deletes all chunks associated with a session_id.
    Called when user session ends or new PDF is uploaded.
    """
    results = collection.get(
        where={"session_id": {"$eq": session_id}}
    )

    if results["ids"]:
        collection.delete(ids=results["ids"])
        print(f"  🗑️  Deleted {len(results['ids'])} chunks for session: {session_id}")


def get_collection_stats() -> Dict:
    """
    Returns stats about the ChromaDB collection.
    Useful for debugging.
    """
    count = collection.count()
    return {
        "collection": CHROMA_COLLECTION_NAME,
        "total_chunks": count,
        "path": CHROMA_DB_PATH
    }