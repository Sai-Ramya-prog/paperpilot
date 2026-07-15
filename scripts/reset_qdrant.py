# scripts/reset_qdrant.py
import sys
import os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../backend"))

from qdrant_client import QdrantClient
from config import QDRANT_URL, QDRANT_API_KEY, QDRANT_COLLECTION_NAME

client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
client.delete_collection(QDRANT_COLLECTION_NAME)
print(f"✅ Deleted collection: {QDRANT_COLLECTION_NAME}")