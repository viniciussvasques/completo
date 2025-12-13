"""
Conversation Manager
Handles conversation history, context management, and session state
"""

import json
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete, and_, or_

from app.core.database import get_db
from app.core.models import Conversation, Message
from app.core.config import settings

class ConversationManager:
    """Manages AI conversations and context"""

    def __init__(self, config=None):
        self.config = config or settings

    async def get_or_create_conversation(
        self,
        session_id: str,
        user_id: Optional[str] = None,
        channel: str = "web",
        metadata: Dict[str, Any] = None
    ) -> Conversation:
        """
        Get existing conversation or create new one

        Args:
            session_id: Unique session identifier
            user_id: Optional user identifier
            channel: Conversation channel (web, api, widget)
            metadata: Additional metadata

        Returns:
            Conversation object
        """
        async with get_db() as db:
            # Try to find existing conversation
            result = await db.execute(
                select(Conversation).where(Conversation.session_id == session_id)
            )
            conversation = result.scalar_one_or_none()

            if conversation:
                # Update last activity
                conversation.updated_at = datetime.utcnow()
                conversation.last_message_at = datetime.utcnow()
                await db.commit()
                return conversation

            # Create new conversation
            new_conversation = Conversation(
                session_id=session_id,
                user_id=user_id,
                channel=channel,
                status="active",
                metadata=metadata or {},
                tags=[],
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
                last_message_at=datetime.utcnow()
            )

            db.add(new_conversation)
            await db.commit()
            await db.refresh(new_conversation)

            return new_conversation

    async def save_message(
        self,
        session_id: str,
        role: str,
        content: str,
        metadata: Dict[str, Any] = None
    ) -> Message:
        """
        Save a message to conversation history

        Args:
            session_id: Conversation session ID
            role: Message role (user, assistant, system)
            content: Message content
            metadata: Additional metadata

        Returns:
            Message object
        """
        async with get_db() as db:
            # Get conversation
            conversation = await self.get_or_create_conversation(session_id)

            # Create message
            message = Message(
                conversation_id=conversation.id,
                role=role,
                content=content,
                metadata=metadata or {},
                created_at=datetime.utcnow()
            )

            db.add(message)

            # Update conversation timestamp
            conversation.last_message_at = datetime.utcnow()
            conversation.updated_at = datetime.utcnow()

            await db.commit()
            await db.refresh(message)

            return message

    async def get_conversation_history(
        self,
        session_id: str,
        limit: int = 50,
        include_system: bool = False
    ) -> List[Dict[str, Any]]:
        """
        Get conversation history

        Args:
            session_id: Conversation session ID
            limit: Maximum number of messages to return
            include_system: Whether to include system messages

        Returns:
            List of message dictionaries
        """
        async with get_db() as db:
            # Get conversation
            result = await db.execute(
                select(Conversation).where(Conversation.session_id == session_id)
            )
            conversation = result.scalar_one_or_none()

            if not conversation:
                return []

            # Build query
            query = select(Message).where(Message.conversation_id == conversation.id)

            if not include_system:
                query = query.where(Message.role != "system")

            query = query.order_by(Message.created_at.desc()).limit(limit)

            result = await db.execute(query)
            messages = result.scalars().all()

            # Convert to dict and reverse to chronological order
            history = []
            for msg in reversed(messages):
                history.append({
                    "role": msg.role,
                    "content": msg.content,
                    "timestamp": msg.created_at.isoformat(),
                    "metadata": msg.metadata or {}
                })

            return history

    async def get_conversation_context(
        self,
        session_id: str,
        max_tokens: int = 2000,
        include_recent: int = 10
    ) -> Dict[str, Any]:
        """
        Get conversation context for LLM prompting

        Args:
            session_id: Conversation session ID
            max_tokens: Maximum token count for context
            include_recent: Minimum recent messages to include

        Returns:
            Context dictionary with history and metadata
        """
        async with get_db() as db:
            # Get conversation
            result = await db.execute(
                select(Conversation).where(Conversation.session_id == session_id)
            )
            conversation = result.scalar_one_or_none()

            if not conversation:
                return {"history": [], "metadata": {}, "summary": ""}

            # Get recent messages
            recent_messages = await self.get_conversation_history(
                session_id, limit=include_recent, include_system=False
            )

            # Calculate token count (rough estimate)
            total_tokens = sum(len(msg["content"].split()) for msg in recent_messages)

            # If we have too many tokens, summarize older messages
            if total_tokens > max_tokens and len(recent_messages) > 5:
                # Keep last 5 messages, summarize the rest
                recent_messages = recent_messages[-5:]
                summary = await self._generate_conversation_summary(session_id, exclude_recent=5)
            else:
                summary = ""

            return {
                "conversation_id": conversation.id,
                "session_id": session_id,
                "history": recent_messages,
                "metadata": conversation.metadata or {},
                "tags": conversation.tags or [],
                "summary": summary,
                "total_messages": len(recent_messages),
                "estimated_tokens": total_tokens
            }

    async def update_conversation_metadata(
        self,
        session_id: str,
        metadata: Dict[str, Any],
        merge: bool = True
    ):
        """
        Update conversation metadata

        Args:
            session_id: Conversation session ID
            metadata: New metadata
            merge: Whether to merge with existing metadata
        """
        async with get_db() as db:
            result = await db.execute(
                select(Conversation).where(Conversation.session_id == session_id)
            )
            conversation = result.scalar_one_or_none()

            if not conversation:
                return

            if merge and conversation.metadata:
                conversation.metadata.update(metadata)
            else:
                conversation.metadata = metadata

            conversation.updated_at = datetime.utcnow()

            await db.commit()

    async def close_conversation(self, session_id: str, reason: str = "user_closed"):
        """Close a conversation"""
        async with get_db() as db:
            result = await db.execute(
                select(Conversation).where(Conversation.session_id == session_id)
            )
            conversation = result.scalar_one_or_none()

            if conversation:
                conversation.status = "closed"
                conversation.metadata = conversation.metadata or {}
                conversation.metadata["closed_reason"] = reason
                conversation.metadata["closed_at"] = datetime.utcnow().isoformat()
                conversation.updated_at = datetime.utcnow()

                await db.commit()

    async def get_conversation_stats(self) -> Dict[str, Any]:
        """Get overall conversation statistics"""
        async with get_db() as db:
            # Total conversations
            result = await db.execute(
                select(Conversation).with_only_columns([
                    Conversation.status,
                    Conversation.channel,
                    Conversation.created_at
                ])
            )
            conversations = result.all()

            stats = {
                "total_conversations": len(conversations),
                "active_conversations": sum(1 for c in conversations if c.status == "active"),
                "closed_conversations": sum(1 for c in conversations if c.status == "closed"),
                "channels": {},
                "daily_stats": {}
            }

            # Channel breakdown
            for conv in conversations:
                channel = conv.channel or "unknown"
                stats["channels"][channel] = stats["channels"].get(channel, 0) + 1

            # Daily stats (last 7 days)
            seven_days_ago = datetime.utcnow() - timedelta(days=7)
            recent_convs = [c for c in conversations if c.created_at >= seven_days_ago]

            for conv in recent_convs:
                date_key = conv.created_at.date().isoformat()
                stats["daily_stats"][date_key] = stats["daily_stats"].get(date_key, 0) + 1

            return stats

    async def cleanup_old_conversations(self, days_old: int = 30):
        """Clean up old conversations and messages"""
        cutoff_date = datetime.utcnow() - timedelta(days=days_old)

        async with get_db() as db:
            # Find old conversations
            result = await db.execute(
                select(Conversation).where(
                    and_(
                        Conversation.status == "closed",
                        Conversation.updated_at < cutoff_date
                    )
                )
            )
            old_conversations = result.scalars().all()

            deleted_count = 0
            for conv in old_conversations:
                # Delete messages first (cascade should handle this)
                await db.execute(
                    delete(Message).where(Message.conversation_id == conv.id)
                )

                # Delete conversation
                await db.delete(conv)
                deleted_count += 1

            await db.commit()

            return {"deleted_conversations": deleted_count}

    async def _generate_conversation_summary(
        self,
        session_id: str,
        exclude_recent: int = 5
    ) -> str:
        """
        Generate a summary of older conversation messages
        This is a simple implementation - in production, you might use an LLM for better summaries
        """
        async with get_db() as db:
            # Get conversation
            result = await db.execute(
                select(Conversation).where(Conversation.session_id == session_id)
            )
            conversation = result.scalar_one_or_none()

            if not conversation:
                return ""

            # Get older messages (excluding most recent)
            result = await db.execute(
                select(Message).where(
                    and_(
                        Message.conversation_id == conversation.id,
                        Message.role != "system"
                    )
                ).order_by(Message.created_at.desc()).offset(exclude_recent).limit(20)
            )
            older_messages = result.scalars().all()

            if not older_messages:
                return ""

            # Simple summary: extract key topics
            user_messages = [msg for msg in older_messages if msg.role == "user"]
            topics = []

            for msg in user_messages[:5]:  # Analyze first 5 user messages
                content = msg.content.lower()
                if "preço" in content or "custo" in content or "valor" in content:
                    topics.append("orçamento/preços")
                elif "sistema" in content or "software" in content:
                    topics.append("desenvolvimento de sistemas")
                elif "app" in content or "mobile" in content:
                    topics.append("aplicativos mobile")
                elif "site" in content or "web" in content:
                    topics.append("desenvolvimento web")

            if topics:
                unique_topics = list(set(topics))
                return f"Conversa anterior abordou: {', '.join(unique_topics)}."
            else:
                return "Conversa anterior sobre serviços de desenvolvimento de software."

    async def search_conversations(
        self,
        query: str,
        limit: int = 20,
        channel: Optional[str] = None,
        status: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Search conversations by content

        Args:
            query: Search query
            limit: Maximum results
            channel: Filter by channel
            status: Filter by status

        Returns:
            List of matching conversations
        """
        async with get_db() as db:
            # Build query
            query_builder = select(Conversation)

            # Add filters
            filters = []
            if channel:
                filters.append(Conversation.channel == channel)
            if status:
                filters.append(Conversation.status == status)

            if filters:
                query_builder = query_builder.where(and_(*filters))

            # For now, return recent conversations
            # In production, you might want full-text search on messages
            query_builder = query_builder.order_by(Conversation.last_message_at.desc()).limit(limit)

            result = await db.execute(query_builder)
            conversations = result.scalars().all()

            # Format results
            results = []
            for conv in conversations:
                results.append({
                    "session_id": conv.session_id,
                    "channel": conv.channel,
                    "status": conv.status,
                    "last_message_at": conv.last_message_at.isoformat() if conv.last_message_at else None,
                    "metadata": conv.metadata or {}
                })

            return results
