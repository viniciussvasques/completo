"""
Admin API for RAG document management
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import shutil
import os
from typing import List, Dict, Any, Optional
from pathlib import Path
import logging

from ..ingestion.ingestion_manager import IngestionManager
from ..vector_store import VectorStore

logger = logging.getLogger(__name__)

# Simple API key authentication
security = HTTPBearer()

router = APIRouter()

# Global instances (would be dependency injected in production)
vector_store = VectorStore()
ingestion_manager = IngestionManager(vector_store)


def verify_admin_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> bool:
    """Verify admin token"""
    # Simple token check - in production, use proper JWT validation
    admin_token = os.getenv("ADMIN_API_TOKEN", "admin-token-123")
    return credentials.credentials == admin_token


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    metadata: Optional[str] = None,  # JSON string
    verified: bool = Depends(verify_admin_token)
):
    """Upload and process a document"""
    try:
        # Parse metadata
        doc_metadata = {}
        if metadata:
            import json
            doc_metadata = json.loads(metadata)

        # Validate file type
        allowed_extensions = ['.txt', '.pdf', '.docx', '.md']
        file_extension = Path(file.filename).suffix.lower()

        if file_extension not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"File type not supported. Allowed: {', '.join(allowed_extensions)}"
            )

        # Save uploaded file temporarily
        temp_dir = Path("temp_uploads")
        temp_dir.mkdir(exist_ok=True)

        temp_file_path = temp_dir / f"upload_{file.filename}"
        with open(temp_file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        try:
            # Process and ingest the document
            result = await ingestion_manager.ingest_file(
                str(temp_file_path),
                metadata={
                    "uploaded_by": "admin_api",
                    "source": "admin_upload",
                    **doc_metadata
                }
            )

            # Clean up temp file
            temp_file_path.unlink(missing_ok=True)

            return result

        except Exception as e:
            # Clean up temp file on error
            temp_file_path.unlink(missing_ok=True)
            raise

    except Exception as e:
        logger.error(f"Upload failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/documents")
async def list_documents(
    limit: int = 50,
    verified: bool = Depends(verify_admin_token)
):
    """List all documents in the RAG system"""
    try:
        documents = await vector_store.list_documents(limit=limit)
        return {"documents": documents, "count": len(documents)}
    except Exception as e:
        logger.error(f"Failed to list documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/documents/{document_id}")
async def get_document_info(
    document_id: str,
    verified: bool = Depends(verify_admin_token)
):
    """Get information about a specific document"""
    try:
        info = await vector_store.get_document_info(document_id)
        if not info:
            raise HTTPException(status_code=404, detail="Document not found")

        return info
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get document info: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/documents/{document_id}")
async def remove_document(
    document_id: str,
    verified: bool = Depends(verify_admin_token)
):
    """Remove a document from the RAG system"""
    try:
        success = await ingestion_manager.remove_document(document_id)

        if not success:
            raise HTTPException(status_code=500, detail="Failed to remove document")

        return {"message": f"Document {document_id} removed successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to remove document: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ingest-directory")
async def ingest_directory(
    directory_path: str,
    recursive: bool = True,
    metadata: Optional[str] = None,
    verified: bool = Depends(verify_admin_token)
):
    """Ingest all documents from a directory"""
    try:
        # Parse metadata
        doc_metadata = {}
        if metadata:
            import json
            doc_metadata = json.loads(metadata)

        result = await ingestion_manager.ingest_directory(
            directory_path,
            metadata={
                "uploaded_by": "admin_api",
                "source": "directory_ingest",
                **doc_metadata
            },
            recursive=recursive
        )

        return result
    except Exception as e:
        logger.error(f"Directory ingestion failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats")
async def get_rag_stats(
    verified: bool = Depends(verify_admin_token)
):
    """Get RAG system statistics"""
    try:
        vector_stats = await vector_store.get_stats()
        ingestion_stats = await ingestion_manager.get_ingestion_stats()

        return {
            "vector_store": vector_stats,
            "ingestion": ingestion_stats,
            "system_health": "healthy" if vector_stats.get("available") else "unhealthy"
        }
    except Exception as e:
        logger.error(f"Failed to get stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/reindex")
async def reindex_documents(
    force: bool = False,
    verified: bool = Depends(verify_admin_token)
):
    """Reindex all documents (useful after configuration changes)"""
    try:
        # This would implement reindexing logic
        # For now, just return not implemented
        return {
            "message": "Reindexing not yet implemented",
            "status": "not_implemented"
        }
    except Exception as e:
        logger.error(f"Reindexing failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
