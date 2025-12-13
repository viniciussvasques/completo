#!/usr/bin/env python3
"""
Command-line script for ingesting documents into the RAG system
"""
import asyncio
import argparse
import sys
import os
from pathlib import Path

# Add the app directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.rag.ingestion.ingestion_manager import IngestionManager
from app.rag.vector_store import VectorStore


async def main():
    parser = argparse.ArgumentParser(description="Ingest documents into RAG system")
    parser.add_argument("path", help="Path to file or directory to ingest")
    parser.add_argument("--recursive", "-r", action="store_true", help="Process directories recursively")
    parser.add_argument("--force", "-f", action="store_true", help="Force reprocessing of already processed files")
    parser.add_argument("--metadata", "-m", help="JSON metadata to attach to documents")
    parser.add_argument("--category", "-c", help="Document category (added to metadata)")

    args = parser.parse_args()

    # Initialize components
    vector_store = VectorStore()
    ingestion_manager = IngestionManager(vector_store)

    # Parse metadata
    metadata = {}
    if args.metadata:
        import json
        try:
            metadata = json.loads(args.metadata)
        except json.JSONDecodeError as e:
            print(f"Error parsing metadata JSON: {e}")
            return 1

    if args.category:
        metadata["category"] = args.category

    path = Path(args.path)

    try:
        if path.is_file():
            print(f"Ingesting file: {path}")
            result = await ingestion_manager.ingest_file(str(path), metadata, args.force)

            print(f"Status: {result['status']}")
            if result['status'] == 'success':
                print(f"✓ Processed {result.get('chunks_processed', 0)} chunks")
                print(f"✓ Stored {result.get('chunks_stored', 0)} chunks")
            elif result['status'] == 'skipped':
                print(f"⚠ {result['message']}")
            else:
                print(f"✗ {result['message']}")

        elif path.is_dir():
            print(f"Ingesting directory: {path} (recursive={args.recursive})")
            result = await ingestion_manager.ingest_directory(str(path), metadata, args.recursive, args.force)

            print(f"Processed {result['total_files']} files:")
            print(f"✓ Successful: {result['successful']}")
            print(f"⚠ Skipped: {result['skipped']}")
            print(f"✗ Errors: {result['errors']}")

            if result['errors'] > 0:
                print("\nError details:")
                for res in result['results']:
                    if res['status'] == 'error':
                        print(f"  {res['file_path']}: {res['message']}")

        else:
            print(f"Error: Path {path} does not exist")
            return 1

    except Exception as e:
        print(f"Error during ingestion: {e}")
        return 1

    return 0


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
