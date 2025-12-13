"""
Vector Store for RAG (Retrieval-Augmented Generation)
Uses Qdrant for vector similarity search
"""

import asyncio
from typing import List, Dict, Any, Optional
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams, PointStruct
import hashlib
import uuid
import time

from app.core.config import settings

class VectorStore:
    """Manages vector embeddings for RAG functionality"""

    def __init__(self):
        self.client = None
        self.collection_name = settings.qdrant_collection
        self._initialized = False

    async def initialize(self):
        """Initialize Qdrant connection and create collection if needed"""
        try:
            self.client = QdrantClient(url=settings.qdrant_url)

            # Check if collection exists
            collections = self.client.get_collections()
            collection_names = [c.name for c in collections.collections]

            if self.collection_name not in collection_names:
                # Create collection
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(
                        size=384,  # Size for sentence-transformers embeddings
                        distance=Distance.COSINE
                    )
                )
                print(f"✅ Created Qdrant collection: {self.collection_name}")

            self._initialized = True
            print(f"✅ Vector store initialized: {settings.qdrant_url}")

        except Exception as e:
            print(f"❌ Failed to initialize vector store: {e}")
            raise

    async def add_document(
        self,
        content: str,
        metadata: Dict[str, Any] = None,
        document_id: str = None
    ) -> str:
        """
        Add document to vector store

        Args:
            content: Document content
            metadata: Additional metadata
            document_id: Optional custom ID

        Returns:
            Document ID
        """
        if not self._initialized:
            await self.initialize()

        if not document_id:
            document_id = str(uuid.uuid4())

        # Generate embedding
        embedding = await self._generate_embedding(content)

        # Prepare metadata
        point_metadata = metadata or {}
        point_metadata.update({
            "content": content,
            "content_hash": self._generate_content_hash(content),
            "timestamp": time.time(),
            "chunk_size": len(content)
        })

        # Create point
        point = PointStruct(
            id=document_id,
            vector=embedding,
            payload=point_metadata
        )

        # Upsert to Qdrant
        self.client.upsert(
            collection_name=self.collection_name,
            points=[point]
        )

        return document_id

    async def search_similar(
        self,
        query: str,
        top_k: int = 5,
        score_threshold: float = 0.7,
        filters: Dict[str, Any] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for similar documents

        Args:
            query: Search query
            top_k: Number of results to return
            score_threshold: Minimum similarity score
            filters: Additional filters

        Returns:
            List of similar documents with scores
        """
        if not self._initialized:
            await self.initialize()

        # Generate query embedding
        query_embedding = await self._generate_embedding(query)

        # Prepare search filters
        search_filters = None
        if filters:
            # Convert filters to Qdrant format if needed
            pass

        # Search
        search_result = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_embedding,
            limit=top_k,
            score_threshold=score_threshold,
            query_filter=search_filters
        )

        # Format results
        results = []
        for hit in search_result:
            results.append({
                "id": hit.id,
                "content": hit.payload.get("content", ""),
                "metadata": hit.payload,
                "score": hit.score,
                "distance": 1 - hit.score  # Convert similarity to distance
            })

        return results

    async def delete_document(self, document_id: str):
        """Delete document from vector store"""
        if not self._initialized:
            await self.initialize()

        self.client.delete(
            collection_name=self.collection_name,
            points_selector=[document_id]
        )

    async def update_document(
        self,
        document_id: str,
        content: str = None,
        metadata: Dict[str, Any] = None
    ):
        """Update document in vector store"""
        if not self._initialized:
            await self.initialize()

        # Get existing point
        existing = self.client.retrieve(
            collection_name=self.collection_name,
            ids=[document_id]
        )

        if not existing:
            raise ValueError(f"Document {document_id} not found")

        existing_point = existing[0]

        # Update content if provided
        if content:
            embedding = await self._generate_embedding(content)
            existing_point.vector = embedding

        # Update metadata if provided
        if metadata:
            existing_point.payload.update(metadata)

        # Upsert updated point
        self.client.upsert(
            collection_name=self.collection_name,
            points=[existing_point]
        )

    async def get_collection_stats(self) -> Dict[str, Any]:
        """Get collection statistics"""
        if not self._initialized:
            await self.initialize()

        try:
            collection_info = self.client.get_collection(self.collection_name)
            return {
                "collection_name": self.collection_name,
                "vector_count": collection_info.vectors_count,
                "points_count": collection_info.points_count,
                "status": "active"
            }
        except Exception as e:
            return {
                "collection_name": self.collection_name,
                "status": "error",
                "error": str(e)
            }

    async def _generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for text using sentence-transformers
        Note: In production, consider using dedicated embedding services
        """
        try:
            from sentence_transformers import SentenceTransformer

            # Use a lightweight model for now
            # In production, you might want to use OpenAI embeddings or similar
            model = SentenceTransformer('all-MiniLM-L6-v2')
            embedding = model.encode(text, convert_to_tensor=False)
            return embedding.tolist()

        except ImportError:
            # Fallback: return zero vector (not ideal, but allows system to work)
            print("⚠️ sentence-transformers not available, using fallback embeddings")
            return [0.0] * 384  # Match the vector size configured

        except Exception as e:
            print(f"❌ Error generating embedding: {e}")
            return [0.0] * 384

    def _generate_content_hash(self, content: str) -> str:
        """Generate SHA256 hash of content for deduplication"""
        return hashlib.sha256(content.encode('utf-8')).hexdigest()

    async def health_check(self) -> Dict[str, Any]:
        """Check vector store health"""
        try:
            if not self._initialized:
                await self.initialize()

            # Try to get collection info
            collection_info = self.client.get_collection(self.collection_name)

            return {
                "status": "healthy",
                "collection": self.collection_name,
                "vectors_count": collection_info.vectors_count,
                "points_count": collection_info.points_count
            }

        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e)
            }
