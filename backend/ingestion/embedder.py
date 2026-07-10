from openai import OpenAI
from typing import List, Dict
from config import OPENAI_API_KEY, EMBEDDING_MODEL, EMBEDDING_DIMENSIONS

# ── OpenAI client ─────────────────────────────────────────────────────────────
client = OpenAI(api_key=OPENAI_API_KEY)


def embed_texts(texts: List[str]) -> List[List[float]]:
    """
    Converts a list of texts into embeddings using OpenAI API.
    Batches in groups of 100 to avoid API limits.

    Returns:
        List of embeddings (each is a list of 1536 floats)
    """
    all_embeddings = []
    batch_size = 100

    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        print(f"  🔄 Embedding batch {i // batch_size + 1} ({len(batch)} texts)...")

        response = client.embeddings.create(
            model=EMBEDDING_MODEL,
            input=batch,
            dimensions=EMBEDDING_DIMENSIONS
        )

        batch_embeddings = [item.embedding for item in response.data]
        all_embeddings.extend(batch_embeddings)

    return all_embeddings


def embed_query(query: str) -> List[float]:
    """
    Embeds a single user query.
    OpenAI embeddings don't need any instruction prefix
    unlike BGE models.
    """
    response = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=query,
        dimensions=EMBEDDING_DIMENSIONS
    )

    return response.data[0].embedding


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

    print(f"  🔄 Embedding {len(texts)} chunks with {EMBEDDING_MODEL}...")
    embeddings = embed_texts(texts)

    for chunk, embedding in zip(chunks, embeddings):
        chunk["embedding"] = embedding

    print(f"  ✅ Embedding complete — {len(chunks)} chunks embedded")
    return chunks