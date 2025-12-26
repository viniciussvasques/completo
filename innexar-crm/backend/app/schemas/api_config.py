from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class APIConfigBase(BaseModel):
    """Schema base para configurações de API"""
    provider: str = Field(..., description="Provedor da API (openai, anthropic, google, groq)")
    name: str = Field(..., description="Nome descritivo da configuração")
    api_key: Optional[str] = Field(None, description="Chave da API")
    base_url: Optional[str] = Field(None, description="URL base customizada")
    model: Optional[str] = Field(None, description="Modelo padrão")
    is_active: bool = Field(True, description="Se a configuração está ativa")
    priority: int = Field(0, description="Prioridade para fallback")


class APIConfigCreate(APIConfigBase):
    """Schema para criar configuração de API"""
    pass


class APIConfigUpdate(BaseModel):
    """Schema para atualizar configuração de API"""
    name: Optional[str] = None
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    model: Optional[str] = None
    is_active: Optional[bool] = None
    priority: Optional[int] = None


class APIConfigResponse(APIConfigBase):
    """Schema de resposta para configuração de API"""
    id: int
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True


class APIConfigTest(BaseModel):
    """Schema para testar configuração de API"""
    provider: str
    api_key: str
    base_url: Optional[str] = None
    model: Optional[str] = None


class APIConfigTestResponse(BaseModel):
    """Schema de resposta do teste de API"""
    success: bool
    message: str
    model_used: Optional[str] = None
    response_time: Optional[float] = None
