"""
RAG (Retrieval-Augmented Generation) Engine
Combines vector search with LLM generation for context-aware responses
"""

from typing import List, Dict, Any, Optional
import re

from app.core.config import settings
from app.llm.selector import LLMSelector
from app.rag.vector_store import VectorStore

class RAGEngine:
    """RAG engine for context-aware AI responses"""

    def __init__(self, vector_store: VectorStore, config=None):
        self.vector_store = vector_store
        self.config = config or settings
        self.llm_selector = LLMSelector()

    async def initialize(self):
        """Initialize RAG components"""
        await self.vector_store.initialize()
        await self.llm_selector.initialize()

    async def search_relevant_context(
        self,
        query: str,
        top_k: Optional[int] = None,
        filters: Dict[str, Any] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for relevant context using vector similarity

        Args:
            query: Search query
            top_k: Number of results (default from config)
            filters: Additional search filters

        Returns:
            List of relevant documents with metadata
        """
        top_k = top_k or self.config.rag_top_k

        # Search vector store
        results = await self.vector_store.search_similar(
            query=query,
            top_k=top_k,
            score_threshold=self.config.rag_similarity_threshold,
            filters=filters
        )

        # Filter and rank results
        filtered_results = []
        for result in results:
            # Skip if score too low
            if result["score"] < self.config.rag_similarity_threshold:
                continue

            # Clean and format content
            content = self._clean_content(result["content"])

            if len(content) > 100:  # Only include substantial content
                filtered_results.append({
                    "content": content,
                    "metadata": result["metadata"],
                    "score": result["score"],
                    "source": result["metadata"].get("source", "unknown")
                })

        return filtered_results[:top_k]

    async def generate_contextual_response(
        self,
        user_query: str,
        conversation_history: List[Dict[str, Any]] = None,
        system_prompt: str = "",
        additional_context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Generate contextual response using RAG

        Args:
            user_query: User's question/query
            conversation_history: Previous conversation messages
            system_prompt: Base system prompt
            additional_context: Extra context (client info, etc.)

        Returns:
            Response with content, sources, and metadata
        """
        # Get relevant context
        relevant_docs = await self.search_relevant_context(user_query)

        # Build enhanced prompt
        enhanced_prompt = self._build_rag_prompt(
            user_query=user_query,
            relevant_docs=relevant_docs,
            conversation_history=conversation_history or [],
            system_prompt=system_prompt,
            additional_context=additional_context
        )

        # Generate response
        llm_response = await self.llm_selector.generate_response(
            messages=[{"role": "user", "content": enhanced_prompt}],
            temperature=0.7,
            max_tokens=1000
        )

        # Extract sources for transparency
        sources = []
        for doc in relevant_docs[:3]:  # Top 3 sources
            sources.append({
                "content_preview": doc["content"][:200] + "...",
                "score": doc["score"],
                "source": doc["source"]
            })

        return {
            "response": llm_response.content,
            "model_used": llm_response.model_used,
            "provider": llm_response.provider,
            "tokens_used": llm_response.tokens_used,
            "sources": sources,
            "rag_context_used": len(relevant_docs) > 0,
            "context_docs_count": len(relevant_docs)
        }

    async def add_document(
        self,
        content: str,
        metadata: Dict[str, Any] = None,
        chunk_size: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Add document to RAG system with chunking

        Args:
            content: Document content
            metadata: Document metadata
            chunk_size: Size of text chunks

        Returns:
            Result with document ID and chunks created
        """
        chunk_size = chunk_size or self.config.rag_chunk_size
        overlap = self.config.rag_chunk_overlap

        # Chunk the document
        chunks = self._chunk_text(content, chunk_size, overlap)

        # Add each chunk to vector store
        chunk_ids = []
        for i, chunk in enumerate(chunks):
            chunk_metadata = (metadata or {}).copy()
            chunk_metadata.update({
                "chunk_index": i,
                "total_chunks": len(chunks),
                "chunk_size": len(chunk),
                "original_length": len(content)
            })

            chunk_id = await self.vector_store.add_document(
                content=chunk,
                metadata=chunk_metadata
            )
            chunk_ids.append(chunk_id)

        return {
            "document_added": True,
            "chunks_created": len(chunks),
            "chunk_ids": chunk_ids,
            "total_content_length": len(content)
        }

    async def update_document(
        self,
        document_id: str,
        new_content: str = None,
        new_metadata: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Update existing document in RAG system
        """
        if new_content:
            # Re-chunk and update
            result = await self.add_document(new_content, new_metadata)
            # TODO: Remove old chunks
            return result
        else:
            # Just update metadata
            await self.vector_store.update_document(document_id, metadata=new_metadata)
            return {"updated": True, "type": "metadata_only"}

    async def delete_document(self, document_id: str) -> bool:
        """Delete document from RAG system"""
        await self.vector_store.delete_document(document_id)
        return True

    async def get_rag_stats(self) -> Dict[str, Any]:
        """Get RAG system statistics"""
        vector_stats = await self.vector_store.get_collection_stats()
        model_stats = await self.llm_selector.get_provider_health()

        return {
            "vector_store": vector_stats,
            "llm_providers": model_stats,
            "config": {
                "chunk_size": self.config.rag_chunk_size,
                "chunk_overlap": self.config.rag_chunk_overlap,
                "top_k": self.config.rag_top_k,
                "similarity_threshold": self.config.rag_similarity_threshold
            }
        }

    def _build_rag_prompt(
        self,
        user_query: str,
        relevant_docs: List[Dict[str, Any]],
        conversation_history: List[Dict[str, Any]],
        system_prompt: str = "",
        additional_context: Dict[str, Any] = None
    ) -> str:
        """Build comprehensive RAG prompt"""

        prompt_parts = []

        # System prompt
        if system_prompt:
            prompt_parts.append(system_prompt)
        else:
            prompt_parts.append(
                "Você é Helena, assistente virtual especializada da Innexar. "
                "Você é expert APENAS em desenvolvimento de software, SaaS e tecnologia."
            )

        # Conversation history (recent messages)
        if conversation_history:
            prompt_parts.append("\n\nHISTÓRICO RECENTE DA CONVERSA:")
            for msg in conversation_history[-3:]:  # Last 3 messages
                role = "Cliente" if msg["role"] == "user" else "Helena"
                content = msg["content"][:150] + "..." if len(msg["content"]) > 150 else msg["content"]
                prompt_parts.append(f"{role}: {content}")

        # RAG Context
        if relevant_docs:
            prompt_parts.append("\n\nINFORMAÇÕES RELEVANTES DA INNEXAR:")
            for i, doc in enumerate(relevant_docs[:3], 1):  # Top 3 docs
                content = doc["content"][:300] + "..." if len(doc["content"]) > 300 else doc["content"]
                source = doc.get("source", "documento interno")
                score = doc.get("score", 0)
                prompt_parts.append(f"{i}. [{source}, relevância: {score:.2f}] {content}")

        # Additional context (client info, etc.)
        if additional_context:
            if additional_context.get("client_info"):
                prompt_parts.append(f"\n\nINFORMAÇÕES DO CLIENTE: {additional_context['client_info']}")

            if additional_context.get("current_state"):
                prompt_parts.append(f"\n\nESTADO ATUAL DA CONVERSA: {additional_context['current_state']}")

        # User query
        prompt_parts.append(f"\n\nPERGUNTA DO CLIENTE: {user_query}")

        # Instructions
        prompt_parts.append("""
INSTRUÇÕES PARA RESPOSTA:
- Use as informações da Innexar fornecidas quando relevante
- Seja profissional, amigável e técnica
- Foque em soluções de software e tecnologia
- Se precisar executar ações (criar lead, enviar email, etc.), use formato JSON no final
- Mantenha respostas concisas mas completas

Responda de forma útil e personalizada:""")

        return "\n".join(prompt_parts)

    def _chunk_text(self, text: str, chunk_size: int, overlap: int) -> List[str]:
        """Split text into overlapping chunks"""
        if len(text) <= chunk_size:
            return [text]

        chunks = []
        start = 0

        while start < len(text):
            end = start + chunk_size

            # Find sentence boundary if possible
            if end < len(text):
                # Look for sentence endings within the last 100 chars
                sentence_endings = ['. ', '! ', '? ', '\n\n']
                best_boundary = end

                for ending in sentence_endings:
                    last_ending = text.rfind(ending, start, end)
                    if last_ending > end - 100:  # Within reasonable distance
                        best_boundary = last_ending + len(ending)
                        break

                end = best_boundary

            chunk = text[start:end].strip()
            if chunk:  # Don't add empty chunks
                chunks.append(chunk)

            # Move start position with overlap
            start = end - overlap

            # Prevent infinite loop
            if start >= len(text) or len(chunks) > 1000:
                break

        return chunks

    def _clean_content(self, content: str) -> str:
        """Clean and normalize content"""
        if not content:
            return ""

        # Remove excessive whitespace
        content = re.sub(r'\s+', ' ', content.strip())

        # Remove common artifacts
        content = re.sub(r'\n\s*\n', '\n\n', content)  # Multiple newlines

        # Limit length for embedding
        max_length = 2000  # Reasonable limit for embeddings
        if len(content) > max_length:
            content = content[:max_length] + "..."

        return content

    async def reindex_documents(self) -> Dict[str, Any]:
        """Reindex all documents (useful for maintenance)"""
        # TODO: Implement full reindexing
        return {"reindexed": False, "message": "Reindexing not implemented yet"}

    async def optimize_vector_store(self) -> Dict[str, Any]:
        """Optimize vector store performance"""
        # Qdrant handles optimization automatically
        return {"optimized": True, "message": "Vector store optimization handled by Qdrant"}
