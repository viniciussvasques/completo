from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, JSON
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime
import enum

class PriorityLevel(str, enum.Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class SentimentAnalysis(Base):
    __tablename__ = "sentiment_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    contact_id = Column(Integer, ForeignKey("contacts.id"), nullable=False)
    activity_id = Column(Integer, ForeignKey("activities.id"), nullable=True)  # Opcional: análise de atividade específica
    sentiment_score = Column(Float)  # -1.0 a 1.0 (negativo a positivo)
    engagement_score = Column(Integer)  # 0 a 100
    priority = Column(String, default=PriorityLevel.MEDIUM.value)  # high, medium, low
    factors = Column(JSON)  # Fatores que influenciam a análise
    analysis_text = Column(String)  # Texto analisado
    summary = Column(String)  # Resumo da análise
    recommendations = Column(JSON)  # Recomendações geradas
    analyzed_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    contact = relationship("Contact", back_populates="sentiment_analyses")
    activity = relationship("Activity", back_populates="sentiment_analysis")

