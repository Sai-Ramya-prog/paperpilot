from sentence_transformers import SentenceTransformer
from typing import List, Dict
import numpy as np
from config import EMBEDDING_MODEL


# ── Load model once at module level ──────────────────────────────────────────
# This avoids reloading the model on every embedding call
print(f"  🔄 Loading embedding model: {EMBEDDING_MODEL}")
model = SentenceTransformer(EMBEDDING_MODEL)
print(f"  ✅ Embedding model loaded")


def embed_texts(texts: List[str]) -> List[List[float]]:
    """
    Converts a list of texts into embeddings.

    BGE models work best with a query instruction prefix:
    - For documents: no prefix needed
    - For queries:   prefix with "Represent this sentence for searching relevant passages: "

    Returns:
        List of embeddings (each is a list of 768 floats)
    """
    embeddings = model.encode(
        texts,
        normalize_embeddings=True,   # normalize for cosine similarity
        show_progress_bar=False,
        batch_size=32
    )

    return embeddings.tolist()


def embed_query(query: str) -> List[float]:
    """
    Embeds a single user query.
    BGE models require this instruction prefix for queries
    to get best retrieval performance.
    """
    instruction = "Represent this sentence for searching relevant passages: "
    prefixed_query = instruction + query

    embedding = model.encode(
        prefixed_query,
        normalize_embeddings=True,
        show_progress_bar=False
    )

    return embedding.tolist()


def embed_chunks(chunks: List[Dict]) -> List[Dict]:
    """
    Takes list of chunk dicts, adds embedding to each.

    Input:
        [{"id": "...", "text": "...", "metadata": {...}}, ...]

    Output:
        [{"id": "...", "text": "...", "metadata": {...}, "embedding": [...]}, ...]
    """
    if not chunks:
        return []

    texts = [chunk["text"] for chunk in chunks]

    print(f"  🔄 Embedding {len(texts)} chunks...")
    embeddings = embed_texts(texts)

    for chunk, embedding in zip(chunks, embeddings):
        chunk["embedding"] = embedding

    print(f"  ✅ Embedding complete — {len(chunks)} chunks embedded")
    return chunks


def cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
    """
    Computes cosine similarity between two vectors.
    Used for manual similarity checks/debugging.
    Since embeddings are normalized, this is just dot product.
    """
    v1 = np.array(vec1)
    v2 = np.array(vec2)
    return float(np.dot(v1, v2))