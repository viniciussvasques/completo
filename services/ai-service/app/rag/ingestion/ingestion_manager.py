"""
Document ingestion manager for RAG pipeline
"""
import asyncio
import os
from typing import List, Dict, Any, Optional
from pathlib import Path
import logging
from datetime import datetime
import json

from .document_processor import DocumentProcessor
from ..vector_store import VectorStore

logger = logging.getLogger(__name__)


class IngestionManager:
    """Manages document ingestion into the RAG system"""

    def __init__(self, vector_store: VectorStore, processor: Optional[DocumentProcessor] = None):
        self.vector_store = vector_store
        self.processor = processor or DocumentProcessor()
        self.ingestion_log_path = Path("logs/ingestion_log.jsonl")
        self.ingestion_log_path.parent.mkdir(exist_ok=True)

    async def ingest_file(self, file_path: str, metadata: Optional[Dict[str, Any]] = None,
                         force_reprocess: bool = False) -> Dict[str, Any]:
        """Ingest a single file into the RAG system"""
        file_path = Path(file_path)

        try:
            # Check if file was already processed (unless force_reprocess is True)
            if not force_reprocess and await self._is_file_processed(file_path):
                return {
                    "status": "skipped",
                    "message": f"File {file_path.name} already processed",
                    "file_path": str(file_path)
                }

            # Process the document
            logger.info(f"Processing document: {file_path}")
            chunks = self.processor.process_file(str(file_path), metadata)

            if not chunks:
                return {
                    "status": "error",
                    "message": "No content extracted from file",
                    "file_path": str(file_path)
                }

            # Store chunks in vector database
            stored_count = 0
            for chunk in chunks:
                try:
                    success = await self.vector_store.store_chunk(chunk)
                    if success:
                        stored_count += 1
                    else:
                        logger.warning(f"Failed to store chunk: {chunk['id']}")
                except Exception as e:
                    logger.error(f"Error storing chunk {chunk['id']}: {e}")

            # Log successful ingestion
            await self._log_ingestion({
                "timestamp": datetime.utcnow().isoformat(),
                "file_path": str(file_path),
                "status": "success",
                "chunks_processed": len(chunks),
                "chunks_stored": stored_count,
                "document_id": chunks[0]["metadata"]["document_id"] if chunks else None
            })

            result_status = "success" if stored_count > 0 else "partial_success"

            return {
                "status": result_status,
                "message": f"Processed {len(chunks)} chunks, stored {stored_count}",
                "file_path": str(file_path),
                "chunks_processed": len(chunks),
                "chunks_stored": stored_count
            }

        except Exception as e:
            logger.error(f"Failed to ingest file {file_path}: {e}")

            # Log failed ingestion
            await self._log_ingestion({
                "timestamp": datetime.utcnow().isoformat(),
                "file_path": str(file_path),
                "status": "error",
                "error": str(e)
            })

            return {
                "status": "error",
                "message": str(e),
                "file_path": str(file_path)
            }

    async def ingest_directory(self, directory_path: str, metadata: Optional[Dict[str, Any]] = None,
                              recursive: bool = True, force_reprocess: bool = False) -> Dict[str, Any]:
        """Ingest all supported files from a directory"""
        directory = Path(directory_path)
        if not directory.exists() or not directory.is_dir():
            raise ValueError(f"Directory not found: {directory_path}")

        supported_extensions = self.processor.get_supported_extensions()
        results = []

        # Find all supported files
        pattern = "**/*" if recursive else "*"
        for ext in supported_extensions:
            for file_path in directory.glob(f"{pattern}{ext}"):
                if file_path.is_file():
                    result = await self.ingest_file(str(file_path), metadata, force_reprocess)
                    results.append(result)

        # Summarize results
        successful = sum(1 for r in results if r["status"] in ["success", "partial_success"])
        skipped = sum(1 for r in results if r["status"] == "skipped")
        errors = sum(1 for r in results if r["status"] == "error")

        return {
            "total_files": len(results),
            "successful": successful,
            "skipped": skipped,
            "errors": errors,
            "results": results
        }

    async def remove_document(self, document_id: str) -> bool:
        """Remove all chunks of a document from the vector store"""
        try:
            success = await self.vector_store.remove_document(document_id)

            if success:
                await self._log_ingestion({
                    "timestamp": datetime.utcnow().isoformat(),
                    "document_id": document_id,
                    "status": "removed"
                })

            return success
        except Exception as e:
            logger.error(f"Failed to remove document {document_id}: {e}")
            return False

    async def get_ingestion_stats(self) -> Dict[str, Any]:
        """Get ingestion statistics"""
        try:
            # Read ingestion log
            stats = {
                "total_ingested": 0,
                "total_chunks": 0,
                "recent_ingestions": [],
                "errors": []
            }

            if self.ingestion_log_path.exists():
                with open(self.ingestion_log_path, 'r') as f:
                    for line in f:
                        if line.strip():
                            entry = json.loads(line)
                            if entry.get("status") == "success":
                                stats["total_ingested"] += 1
                                stats["total_chunks"] += entry.get("chunks_stored", 0)
                            elif entry.get("status") == "error":
                                stats["errors"].append(entry)

                            # Keep last 10 entries
                            if len(stats["recent_ingestions"]) < 10:
                                stats["recent_ingestions"].append(entry)

            # Reverse to show newest first
            stats["recent_ingestions"].reverse()

            return stats
        except Exception as e:
            logger.error(f"Failed to get ingestion stats: {e}")
            return {"error": str(e)}

    async def _is_file_processed(self, file_path: Path) -> bool:
        """Check if file was already processed"""
        if not self.ingestion_log_path.exists():
            return False

        try:
            file_path_str = str(file_path)
            with open(self.ingestion_log_path, 'r') as f:
                for line in f:
                    if line.strip():
                        entry = json.loads(line)
                        if (entry.get("file_path") == file_path_str and
                            entry.get("status") in ["success", "partial_success"]):
                            # Check if file was modified since last processing
                            if file_path.exists():
                                file_mtime = file_path.stat().st_mtime
                                processed_time = datetime.fromisoformat(entry["timestamp"].replace('Z', '+00:00')).timestamp()
                                if file_mtime <= processed_time:
                                    return True
                            else:
                                return True  # File no longer exists but was processed
        except Exception as e:
            logger.error(f"Error checking if file processed: {e}")

        return False

    async def _log_ingestion(self, entry: Dict[str, Any]):
        """Log ingestion activity"""
        try:
            with open(self.ingestion_log_path, 'a') as f:
                f.write(json.dumps(entry, ensure_ascii=False) + '\n')
        except Exception as e:
            logger.error(f"Failed to log ingestion: {e}")
