"""
Modelo para sessões de chat com IA
"""
from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from enum import Enum

Base = declarative_base()

class ChatSessionState(str, Enum):
    """Estados do funil de vendas"""
    SAUDACAO = "saudacao"
    COLETA_LEAD = "coleta_lead"
    DESCOBERTA_NECESSIDADE = "descoberta_necessidade"
    APRESENTACAO_SOLUCAO = "apresentacao_solucao"
    ORCAMENTO = "orcamento"
    FECHAMENTO = "fechamento"
    POS_VENDA = "pos_venda"
    CONVERSA_GERAL = "conversa_geral"

class ChatSession(Base):
    """Tabela para armazenar sessões de chat"""
    __tablename__ = "chat_sessions"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(255), unique=True, index=True, nullable=False)
    state = Column(String(50), default=ChatSessionState.SAUDACAO.value)

    # Dados coletados
    collected_data = Column(JSON, default=dict)  # nome, email, telefone, empresa, necessidade, etc.

    # Histórico da conversa
    conversation_history = Column(JSON, default=list)  # Lista de mensagens

    # Metadados
    language = Column(String(10), default="pt")
    source = Column(String(50), default="website")  # website, whatsapp, etc.
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Controle de qualidade
    lead_created = Column(Boolean, default=False)
    opportunity_created = Column(Boolean, default=False)
    quote_requested = Column(Boolean, default=False)

    # Última atividade
    last_message_at = Column(DateTime(timezone=True), server_default=func.now())

    def update_state(self, new_state: ChatSessionState):
        """Atualiza o estado da sessão"""
        self.state = new_state.value
        self.updated_at = func.now()

    def add_message(self, role: str, content: str, timestamp=None):
        """Adiciona mensagem ao histórico"""
        from datetime import datetime

        if self.conversation_history is None:
            self.conversation_history = []

        message = {
            "role": role,
            "content": content,
            "timestamp": timestamp or datetime.utcnow().isoformat()
        }

        self.conversation_history.append(message)
        self.last_message_at = datetime.utcnow()

    def get_collected_data(self, key: str = None):
        """Retorna dados coletados ou valor específico"""
        if self.collected_data is None:
            self.collected_data = {}

        if key:
            return self.collected_data.get(key)
        return self.collected_data

    def set_collected_data(self, key: str, value):
        """Define valor nos dados coletados"""
        if self.collected_data is None:
            self.collected_data = {}

        self.collected_data[key] = value

    def has_data(self, key: str) -> bool:
        """Verifica se determinado dado foi coletado"""
        return key in (self.collected_data or {}) and self.collected_data[key]

    def get_last_user_message(self):
        """Retorna última mensagem do usuário"""
        if not self.conversation_history:
            return None

        for msg in reversed(self.conversation_history):
            if msg.get("role") == "user":
                return msg

        return None

    def get_message_count(self) -> int:
        """Retorna o número total de mensagens na conversa"""
        return len(self.conversation_history or [])

    def get_conversation_summary(self) -> str:
        """Retorna resumo da conversa para contexto"""
        if not self.conversation_history:
            return ""

        summary = []
        for msg in self.conversation_history[-10:]:  # Últimas 10 mensagens
            role = "Cliente" if msg["role"] == "user" else "Atendente"
            summary.append(f"{role}: {msg['content'][:100]}...")

        return " | ".join(summary)
