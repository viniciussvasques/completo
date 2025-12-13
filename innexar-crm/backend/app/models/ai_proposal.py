from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Boolean, JSON
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime

class AIProposal(Base):
    __tablename__ = "ai_proposals"
    
    id = Column(Integer, primary_key=True, index=True)
    opportunity_id = Column(Integer, ForeignKey("opportunities.id"), nullable=False)
    content = Column(Text, nullable=False)  # HTML/Markdown da proposta
    content_html = Column(Text)  # Versão HTML renderizada
    content_pdf = Column(String)  # Caminho para PDF gerado (opcional)
    edited = Column(Boolean, default=False)
    sent = Column(Boolean, default=False)
    sent_at = Column(DateTime, nullable=True)
    proposal_metadata = Column(JSON)  # Informações adicionais (template usado, versão, etc.)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    opportunity = relationship("Opportunity", back_populates="ai_proposals")

