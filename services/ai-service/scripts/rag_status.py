#!/usr/bin/env python3
"""
Check RAG system status and statistics
"""
import asyncio
import sys
import os
import json

# Add the app directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.rag.ingestion.ingestion_manager import IngestionManager
from app.rag.vector_store import VectorStore


async def main():
    # Initialize components
    vector_store = VectorStore()
    ingestion_manager = IngestionManager(vector_store)

    print("🔍 RAG System Status")
    print("=" * 50)

    # Vector store stats
    print("\n📊 Vector Store:")
    vector_stats = await vector_store.get_stats()

    if vector_stats.get("available"):
        print(f"  ✓ Connected to Qdrant")
        print(f"  📁 Collection: {vector_stats.get('collection_name')}")
        print(f"  🔢 Vectors: {vector_stats.get('vector_count', 0)}")
        print(f"  📏 Vector size: {vector_stats.get('vector_size', 0)}")
        print(f"  📐 Distance: {vector_stats.get('distance_metric', 'unknown')}")
    else:
        print(f"  ✗ Not available: {vector_stats.get('error', 'Unknown error')}")

    # Ingestion stats
    print("\n📈 Ingestion Statistics:")
    ingestion_stats = await ingestion_manager.get_ingestion_stats()

    print(f"  📄 Total documents ingested: {ingestion_stats.get('total_ingested', 0)}")
    print(f"  🧩 Total chunks: {ingestion_stats.get('total_chunks', 0)}")
    print(f"  ⚠️  Recent errors: {len(ingestion_stats.get('errors', []))}")

    if ingestion_stats.get('recent_ingestions'):
        print(f"\n📋 Recent Activity:")
        for entry in ingestion_stats['recent_ingestions'][:5]:  # Last 5
            status_icon = "✓" if entry.get('status') == 'success' else "⚠" if entry.get('status') == 'error' else "?"
            filename = entry.get('file_path', 'unknown').split('/')[-1]
            chunks = entry.get('chunks_stored', 0)
            print(f"  {status_icon} {filename} ({chunks} chunks)")

    # List some documents
    print("\n📚 Sample Documents:")
    documents = await vector_store.list_documents(limit=5)

    if documents:
        for doc in documents:
            print(f"  📄 {doc.get('filename', 'unknown')} ({doc.get('file_type', 'unknown')})")
            print(f"     ID: {doc.get('document_id', 'unknown')[:16]}...")
            print(f"     Chunks: {doc.get('chunk_count', 0)}, Size: {doc.get('total_size', 0)} chars")
            print()
    else:
        print("  No documents found")

    print("\n🏥 System Health:")
    health_status = "✓ Healthy" if vector_stats.get("available") else "✗ Unhealthy"
    print(f"  {health_status}")


if __name__ == "__main__":
    asyncio.run(main())
