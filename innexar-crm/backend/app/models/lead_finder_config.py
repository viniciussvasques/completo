"""
Modelo para configurações de APIs de busca de leads
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime
import enum

class LeadFinderProvider(str, enum.Enum):
    GOOGLE_MAPS = "google_maps"  # Google Maps Places API
    LINKEDIN = "linkedin"  # LinkedIn API
    FACEBOOK = "facebook"  # Facebook Business API
    YELP = "yelp"  # Yelp Fusion API
    FOURSQUARE = "foursquare"  # Foursquare Places API
    CLEARBIT = "clearbit"  # Clearbit Enrichment API
    HUNTER = "hunter"  # Hunter.io API
    APOLLO = "apollo"  # Apollo.io API
    ZOOMINFO = "zoominfo"  # ZoomInfo API

class LeadFinderConfig(Base):
    """Configuração de APIs para busca de leads"""
    __tablename__ = "lead_finder_configs"
    
    id = Column(Integer, primary_key=True, index=True)
    provider = Column(String(50), nullable=False, unique=True)  # google_maps, linkedin, etc.
    api_key = Column(Text, nullable=True)  # API key (criptografado em produção)
    api_secret = Column(Text, nullable=True)  # API secret (quando necessário)
    base_url = Column(String(500), nullable=True)  # URL base da API
    is_active = Column(Boolean, default=False)  # Se está ativo
    status = Column(String(20), default="inactive")  # active, inactive, error
    
    # Configurações adicionais (JSON)
    # Exemplo: {"project_id": "xxx", "rate_limit": 100, "region": "us"}
    config = Column(JSON, nullable=True)
    
    # Metadados
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_tested_at = Column(DateTime, nullable=True)
    last_error = Column(Text, nullable=True)
    
    # Relationships
    created_by = relationship("User", foreign_keys=[created_by_id])

