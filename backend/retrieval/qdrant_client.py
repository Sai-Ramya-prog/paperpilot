from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct,
    Filter,
    FieldCondition,
    MatchValue,
)
from typing import List, Dict, Optional
import uuid
from config import (
    QDRANT_URL,
    QDRANT_API_KEY,
    QDRANT_COLLECTION_NAME,
    EMBEDDING_DIMENSIONS,
    TOP_K_RESULTS
)

# ── Create collection if not exists ──────────────────────────────────────────

def ensure_collection_exists() -> None:
    """
    Creates the Qdrant collection if it doesn't exist.
    Called once on startup.
    """
    existing = [c.name for c in client.get_collections().collections]

    if QDRANT_COLLECTION_NAME not in existing:
        client.create_collection(
            collection_name=QDRANT_COLLECTION_NAME,
            vectors_config=VectorParams(
                size=EMBEDDING_DIMENSIONS,   # 1536 for text-embedding-3-small
                distance=Distance.COSINE
            )
        )
        client.create_payload_index(
            collection_name=QDRANT_COLLECTION_NAME,
            field_name="paper",
            field_schema="keyword"
        )
        # Create payload index for other filter fields
        client.create_payload_index(
            collection_name=QDRANT_COLLECTION_NAME,
            field_name="source_type",
            field_schema="keyword"
        )
        client.create_payload_index(
            collection_name=QDRANT_COLLECTION_NAME,
            field_name="session_id",
            field_schema="keyword"
        )
        print(f"  ✅ Created Qdrant collection: {QDRANT_COLLECTION_NAME}")
    else:
        print(f"  ✅ Collection already exists: {QDRANT_COLLECTION_NAME}")


# ── Initialize Qdrant client ──────────────────────────────────────────────────
print(f"  🔄 Connecting to Qdrant at: {QDRANT_URL}")
client = QdrantClient(
    url=QDRANT_URL,
    api_key=QDRANT_API_KEY
)
print(f"  ✅ Qdrant connected")

ensure_collection_exists()

# ── Store ─────────────────────────────────────────────────────────────────────

def store_chunks(chunks: List[Dict]) -> None:
    """
    Stores embedded chunks into Qdrant collection.

    Each chunk must have:
    - id
    - text
    - embedding
    - metadata
    """
    if not chunks:
        return

    points = []

    for chunk in chunks:
        # Qdrant needs UUID or integer as point id
        point_id = str(uuid.uuid4())

        # Flatten metadata + text into payload
        payload = {
            "chunk_id" : chunk["id"],
            "text"     : chunk["text"],
            **chunk["metadata"]
        }

        points.append(
            PointStruct(
                id     = point_id,
                vector = chunk["embedding"],
                payload= payload
            )
        )

    # Upload in batches of 100
    batch_size = 20
    for i in range(0, len(points), batch_size):
        batch = points[i:i + batch_size]
        client.upsert(
            collection_name=QDRANT_COLLECTION_NAME,
            points=batch
        )

    print(f"  ✅ Stored {len(chunks)} chunks in Qdrant")


# ── Query ─────────────────────────────────────────────────────────────────────

def query_collection(
    query_embedding: List[float],
    top_k: int = TOP_K_RESULTS,
    filter_section: Optional[str] = None,
    filter_source: Optional[str] = None,
    session_id: Optional[str] = None
) -> List[Dict]:
    """
    Queries Qdrant for most similar chunks.
    """
    # Build filter conditions
    conditions = []

    if filter_section:
        conditions.append(
            FieldCondition(key="section", match=MatchValue(value=filter_section))
        )
    if filter_source:
        conditions.append(
            FieldCondition(key="source_type", match=MatchValue(value=filter_source))
        )
    if session_id:
        conditions.append(
            FieldCondition(key="session_id", match=MatchValue(value=session_id))
        )

    query_filter = Filter(must=conditions) if conditions else None
  
    response = client.query_points(
    collection_name=QDRANT_COLLECTION_NAME,
    query=query_embedding,
    query_filter=query_filter,
    limit=top_k,
    with_payload=True,
    )

    results = response.points
    return format_results(results)


def format_results(results) -> List[Dict]:
    """
    Formats raw Qdrant results into clean list of dicts.
    """
    formatted = []

    for result in results:
        payload = result.payload
        formatted.append({
            "text"    : payload.get("text", ""),
            "metadata": {
                "paper"      : payload.get("paper", "Unknown"),
                "year"       : payload.get("year", "?"),
                "section"    : payload.get("section", "unknown"),
                "subsection" : payload.get("subsection", "none"),
                "page"       : payload.get("page", "?"),
                "source_type": payload.get("source_type", "knowledge_base"),
                "session_id" : payload.get("session_id", None)
            },
            "score"   : round(result.score, 4)
        })

    formatted.sort(key=lambda x: x["score"], reverse=True)
    return formatted


# ── Check ─────────────────────────────────────────────────────────────────────

def is_paper_ingested(paper_name: str) -> bool:
    """
    Checks if a paper already exists in Qdrant.
    Prevents duplicate ingestion.
    """
    try:
        # Create collection if not exists first
        ensure_collection_exists()
        
        results = client.scroll(
            collection_name=QDRANT_COLLECTION_NAME,
            scroll_filter=Filter(
                must=[FieldCondition(key="paper", match=MatchValue(value=paper_name))]
            ),
            limit=1
        )
        return len(results[0]) > 0

    except Exception as e:
        print(f"  ℹ️  is_paper_ingested check failed: {e}")
        return False  

# ── Delete ────────────────────────────────────────────────────────────────────

def delete_session_chunks(session_id: str) -> None:
    """
    Deletes all chunks associated with a session_id.
    """
    client.delete(
        collection_name=QDRANT_COLLECTION_NAME,
        points_selector=Filter(
            must=[FieldCondition(key="session_id", match=MatchValue(value=session_id))]
        )
    )
    print(f"  🗑️  Deleted chunks for session: {session_id}")


# ── Stats ─────────────────────────────────────────────────────────────────────

def get_collection_stats() -> Dict:
    """
    Returns stats about the Qdrant collection.
    """
    ensure_collection_exists()
    info = client.get_collection(QDRANT_COLLECTION_NAME)
    return {
        "collection"  : QDRANT_COLLECTION_NAME,
        "total_chunks": info.points_count,
        "url"         : QDRANT_URL
    }