"""
Vector store for RAG system
"""
import os
from typing import List, Dict, Any, Optional
import logging
from datetime import datetime
import json

logger = logging.getLogger(__name__)

try:
    from qdrant_client import QdrantClient
    from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
    QDRANT_AVAILABLE = True
except ImportError:
    QDRANT_AVAILABLE = False
    logger.warning("Qdrant client not available")

try:
    import sentence_transformers
    EMBEDDINGS_AVAILABLE = True
except ImportError:
    EMBEDDINGS_AVAILABLE = False
    logger.warning("Sentence transformers not available")


class VectorStore:
    """Vector database wrapper for RAG"""

    def __init__(self, collection_name: str = "documents"):
        self.collection_name = collection_name
        self.client = None
        self.embedder = None
        self._initialize()

    def _initialize(self):
        """Initialize vector store components"""
        if not QDRANT_AVAILABLE:
            logger.error("Qdrant not available")
            return

        try:
            # Initialize Qdrant client
            qdrant_url = os.getenv("QDRANT_URL", "http://localhost:6333")
            qdrant_api_key = os.getenv("QDRANT_API_KEY")

            if qdrant_api_key:
                self.client = QdrantClient(url=qdrant_url, api_key=qdrant_api_key)
            else:
                self.client = QdrantClient(url=qdrant_url)

            # Test connection
            self.client.get_collections()
            logger.info("Qdrant connection established")

        except Exception as e:
            logger.error(f"Failed to connect to Qdrant: {e}")
            self.client = None

        # Initialize embedder
        if EMBEDDINGS_AVAILABLE:
            try:
                self.embedder = sentence_transformers.SentenceTransformer('all-MiniLM-L6-v2')
                logger.info("Embeddings model loaded")
            except Exception as e:
                logger.error(f"Failed to load embeddings model: {e}")
                self.embedder = None
        else:
            logger.warning("Embeddings not available")

        # Create collection if it doesn't exist
        self._ensure_collection()

    def _ensure_collection(self):
        """Ensure the collection exists"""
        if not self.client:
            return

        try:
            collections = self.client.get_collections()
            collection_names = [c.name for c in collections.collections]

            if self.collection_name not in collection_names:
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(size=384, distance=Distance.COSINE)
                )
                logger.info(f"Created collection: {self.collection_name}")
        except Exception as e:
            logger.error(f"Failed to ensure collection: {e}")

    async def store_chunk(self, chunk: Dict[str, Any]) -> bool:
        """Store a document chunk"""
        if not self._is_available():
            return False

        try:
            # Generate embedding
            embedding = self.embedder.encode(chunk["content"]).tolist()

            # Prepare metadata
            metadata = {
                **chunk["metadata"],
                "stored_at": datetime.utcnow().isoformat(),
                "content_length": len(chunk["content"])
            }

            # Create point
            point = PointStruct(
                id=chunk["id"],
                vector=embedding,
                payload={
                    "content": chunk["content"],
                    "metadata": metadata
                }
            )

            # Upsert to collection
            self.client.upsert(
                collection_name=self.collection_name,
                points=[point]
            )

            return True

        except Exception as e:
            logger.error(f"Failed to store chunk {chunk['id']}: {e}")
            return False

    async def search(self, query: str, limit: int = 5, filters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search for relevant documents"""
        if not self._is_available():
            return {"documents": [], "query": query}

        try:
            # Generate query embedding
            query_embedding = self.embedder.encode(query).tolist()

            # Build filter if provided
            search_filter = None
            if filters:
                conditions = []
                for key, value in filters.items():
                    conditions.append(
                        FieldCondition(
                            key=f"metadata.{key}",
                            match=MatchValue(value=value)
                        )
                    )
                if conditions:
                    search_filter = Filter(must=conditions)

            # Search
            search_result = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                limit=limit,
                query_filter=search_filter
            )

            # Format results
            documents = []
            for hit in search_result:
                doc = {
                    "id": hit.id,
                    "score": hit.score,
                    "content": hit.payload.get("content", ""),
                    "metadata": hit.payload.get("metadata", {})
                }
                documents.append(doc)

            return {
                "documents": documents,
                "query": query,
                "total_found": len(documents)
            }

        except Exception as e:
            logger.error(f"Search failed: {e}")
            return {"documents": [], "query": query, "error": str(e)}

    async def remove_document(self, document_id: str) -> bool:
        """Remove all chunks of a document"""
        if not self._is_available():
            return False

        try:
            # Find all points with this document_id
            filter_condition = Filter(
                must=[
                    FieldCondition(
                        key="metadata.document_id",
                        match=MatchValue(value=document_id)
                    )
                ]
            )

            # Delete points
            self.client.delete(
                collection_name=self.collection_name,
                points_selector=filter_condition
            )

            return True

        except Exception as e:
            logger.error(f"Failed to remove document {document_id}: {e}")
            return False

    async def get_document_info(self, document_id: str) -> Optional[Dict[str, Any]]:
        """Get information about a document"""
        if not self._is_available():
            return None

        try:
            # Search for document chunks
            filter_condition = Filter(
                must=[
                    FieldCondition(
                        key="metadata.document_id",
                        match=MatchValue(value=document_id)
                    )
                ]
            )

            results = self.client.scroll(
                collection_name=self.collection_name,
                scroll_filter=filter_condition,
                limit=1
            )

            if results and results[0]:
                point = results[0][0]
                return {
                    "document_id": document_id,
                    "chunk_count": len(results[0]),
                    "metadata": point.payload.get("metadata", {}),
                    "sample_content": point.payload.get("content", "")[:200] + "..."
                }

            return None

        except Exception as e:
            logger.error(f"Failed to get document info {document_id}: {e}")
            return None

    async def list_documents(self, limit: int = 50) -> List[Dict[str, Any]]:
        """List all documents in the store"""
        if not self._is_available():
            return []

        try:
            # Get all points and group by document_id
            results = self.client.scroll(
                collection_name=self.collection_name,
                limit=limit * 10  # Get more to account for multiple chunks per document
            )

            documents = {}
            for point in results[0]:
                metadata = point.payload.get("metadata", {})
                doc_id = metadata.get("document_id")

                if doc_id:
                    if doc_id not in documents:
                        documents[doc_id] = {
                            "document_id": doc_id,
                            "filename": metadata.get("filename", "Unknown"),
                            "file_type": metadata.get("file_type", "unknown"),
                            "uploaded_at": metadata.get("uploaded_at"),
                            "chunk_count": 0,
                            "total_size": 0
                        }

                    documents[doc_id]["chunk_count"] += 1
                    documents[doc_id]["total_size"] += metadata.get("chunk_length", 0)

            return list(documents.values())[:limit]

        except Exception as e:
            logger.error(f"Failed to list documents: {e}")
            return []

    async def get_stats(self) -> Dict[str, Any]:
        """Get vector store statistics"""
        if not self._is_available():
            return {"available": False}

        try:
            collection_info = self.client.get_collection(self.collection_name)

            return {
                "available": True,
                "collection_name": self.collection_name,
                "vector_count": collection_info.points_count,
                "vector_size": collection_info.config.params.vectors.size,
                "distance_metric": collection_info.config.params.vectors.distance.value
            }

        except Exception as e:
            logger.error(f"Failed to get stats: {e}")
            return {"available": False, "error": str(e)}

    def _is_available(self) -> bool:
        """Check if vector store is available"""
        return self.client is not None and self.embedder is not None
