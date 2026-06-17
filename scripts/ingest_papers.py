import sys
import os

# Add backend to path so we can import from it
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../backend"))

from backend.ingestion.ingestion_pipeline import ingest_knowledge_base
from backend.retrieval.chromadb_client import get_collection_stats


if __name__ == "__main__":
    print("\n🚀 PaperPilot — Knowledge Base Ingestion")
    print("=" * 50)

    # Run ingestion
    ingest_knowledge_base()

    # Print final stats
    stats = get_collection_stats()
    print(f"\n📊 Final ChromaDB Stats:")
    print(f"   Collection : {stats['collection']}")
    print(f"   Total Chunks: {stats['total_chunks']}")
    print(f"   Path        : {stats['path']}")
    print("\n✅ Done! You can now start the API server.\n")