from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Boolean, JSON, Float
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime

class TrainingSection(Base):
    """Seções do curso de capacitação"""
    __tablename__ = "training_sections"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    slug = Column(String, unique=True, nullable=False, index=True)  # overview, business-model, etc
    icon = Column(String)  # emoji ou nome do ícone
    order = Column(Integer, default=0)  # Ordem de exibição
    content = Column(Text, nullable=False)  # Conteúdo em HTML ou Markdown
    section_metadata = Column(JSON)  # Metadados adicionais (vídeos, links, etc)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relacionamentos
    user_progress = relationship("TrainingProgress", back_populates="section")

class TrainingProgress(Base):
    """Progresso de cada usuário no curso"""
    __tablename__ = "training_progress"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    section_id = Column(Integer, ForeignKey("training_sections.id"), nullable=False)
    completed = Column(Boolean, default=False)
    completed_at = Column(DateTime, nullable=True)
    time_spent_minutes = Column(Integer, default=0)  # Tempo gasto na seção
    notes = Column(Text)  # Notas do usuário sobre a seção
    quiz_score = Column(Float, nullable=True)  # Score em quiz (0-100)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relacionamentos
    user = relationship("User", backref="training_progress")
    section = relationship("TrainingSection", back_populates="user_progress")
    
    # Índice único para evitar duplicatas
    __table_args__ = (
        {'extend_existing': True},
    )

class TrainingQuiz(Base):
    """Quizzes para avaliar aprendizado"""
    __tablename__ = "training_quizzes"
    
    id = Column(Integer, primary_key=True, index=True)
    section_id = Column(Integer, ForeignKey("training_sections.id"), nullable=False)
    question = Column(Text, nullable=False)
    options = Column(JSON, nullable=False)  # Array de opções
    correct_answer = Column(Integer, nullable=False)  # Índice da resposta correta
    explanation = Column(Text)  # Explicação da resposta correta
    order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relacionamentos
    section = relationship("TrainingSection", backref="quizzes")

