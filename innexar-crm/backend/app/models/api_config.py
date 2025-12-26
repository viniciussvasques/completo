from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from sqlalchemy.sql import func
from app.core.database import Base


class APIConfig(Base):
    """Modelo para armazenar configurações de APIs externas"""

    __tablename__ = "api_configs"

    id = Column(Integer, primary_key=True, index=True)
    provider = Column(String(50), nullable=False, index=True)  # openai, anthropic, google, groq
    name = Column(String(100), nullable=False)  # Nome descritivo
    api_key = Column(Text, nullable=True)  # Chave da API (criptografada)
    base_url = Column(String(500), nullable=True)  # URL base customizada
    model = Column(String(100), nullable=True)  # Modelo padrão
    is_active = Column(Boolean, default=True)  # Se está ativo
    priority = Column(Integer, default=0)  # Prioridade para fallback
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<APIConfig(provider={self.provider}, name={self.name}, active={self.is_active})>"
