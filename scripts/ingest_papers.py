import sys
import os

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../backend"))

from ingestion.ingestion_pipeline import ingest_knowledge_base
from retrieval.qdrant_client import get_collection_stats


if __name__ == "__main__":
    print("\n🚀 PaperPilot — Knowledge Base Ingestion")
    print("=" * 50)

    ingest_knowledge_base()

    stats = get_collection_stats()
    print(f"\n📊 Final Qdrant Stats:")
    print(f"   Collection  : {stats['collection']}")
    print(f"   Total Chunks: {stats['total_chunks']}")
    print(f"   URL         : {stats['url']}")
    print("\n✅ Done! You can now start the API server.\n")