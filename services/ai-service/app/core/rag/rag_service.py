"""
RAG (Retrieval-Augmented Generation) service
"""
import os
from typing import List, Dict, Any, Optional
import logging
from ..config import settings

logger = logging.getLogger(__name__)

try:
    from qdrant_client import QdrantClient
    from qdrant_client.models import Distance, VectorParams, PointStruct
    QDRANT_AVAILABLE = True
except ImportError:
    QDRANT_AVAILABLE = False
    logger.warning("Qdrant client not available, RAG will be disabled")

try:
    import sentence_transformers
    EMBEDDINGS_AVAILABLE = True
except ImportError:
    EMBEDDINGS_AVAILABLE = False
    logger.warning("Sentence transformers not available, embeddings will be disabled")


class RAGService:
    """Service for RAG functionality using Qdrant"""

    def __init__(self):
        self.collection_name = "innexar_docs"
        self.client = None
        self.embedder = None
        self._initialize_clients()

    def _initialize_clients(self):
        """Initialize Qdrant and embedding clients"""
        if not QDRANT_AVAILABLE:
            logger.warning("Qdrant not available")
            return

        try:
            # Initialize Qdrant client
            if settings.qdrant_api_key:
                self.client = QdrantClient(url=settings.qdrant_url, api_key=settings.qdrant_api_key)
            else:
                self.client = QdrantClient(url=settings.qdrant_url)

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

    def is_available(self) -> bool:
        """Check if RAG is available"""
        return self.client is not None and self.embedder is not None

    async def search(self, query: str, limit: int = 3) -> Dict[str, Any]:
        """Search for relevant documents"""
        if not self.is_available():
            return {"documents": [], "context": ""}

        try:
            # Generate embedding for query
            query_embedding = self.embedder.encode(query).tolist()

            # Search in Qdrant
            search_result = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                limit=limit
            )

            # Format results
            documents = []
            context_parts = []

            for hit in search_result:
                doc = {
                    "id": hit.id,
                    "score": hit.score,
                    "content": hit.payload.get("content", ""),
                    "metadata": hit.payload.get("metadata", {})
                }
                documents.append(doc)
                context_parts.append(f"Content: {doc['content']}\nScore: {doc['score']}")

            return {
                "documents": documents,
                "context": "\n\n".join(context_parts)
            }

        except Exception as e:
            logger.error(f"RAG search error: {e}")
            return {"documents": [], "context": "", "error": str(e)}

    def add_document(self, content: str, metadata: Optional[Dict[str, Any]] = None) -> bool:
        """Add a document to the RAG index"""
        if not self.is_available():
            return False

        try:
            # Generate embedding
            embedding = self.embedder.encode(content).tolist()

            # Create point
            point = PointStruct(
                id=str(hash(content)),  # Simple ID generation
                vector=embedding,
                payload={
                    "content": content,
                    "metadata": metadata or {}
                }
            )

            # Upsert to collection
            self.client.upsert(
                collection_name=self.collection_name,
                points=[point]
            )

            return True

        except Exception as e:
            logger.error(f"Failed to add document: {e}")
            return False

    def create_collection(self):
        """Create the collection if it doesn't exist"""
        if not self.client:
            return

        try:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=384, distance=Distance.COSINE)
            )
            logger.info(f"Created collection: {self.collection_name}")
        except Exception as e:
            logger.warning(f"Collection creation failed (might already exist): {e}")


# Global instance
rag_service = RAGService()
