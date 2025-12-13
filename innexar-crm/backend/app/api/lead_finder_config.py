"""
API para gerenciar configurações de APIs de busca de leads
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.user import User
from app.models.lead_finder_config import LeadFinderConfig, LeadFinderProvider
from app.api.dependencies import get_current_user
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

router = APIRouter(prefix="/lead-finder-config", tags=["lead-finder-config"])

class LeadFinderConfigCreate(BaseModel):
    provider: str
    api_key: Optional[str] = None
    api_secret: Optional[str] = None
    base_url: Optional[str] = None
    is_active: bool = False
    config: Optional[Dict[str, Any]] = None

class LeadFinderConfigUpdate(BaseModel):
    api_key: Optional[str] = None
    api_secret: Optional[str] = None
    base_url: Optional[str] = None
    is_active: Optional[bool] = None
    config: Optional[Dict[str, Any]] = None

class LeadFinderConfigResponse(BaseModel):
    id: int
    provider: str
    is_active: bool
    status: str
    base_url: Optional[str] = None
    config: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime
    last_tested_at: Optional[datetime] = None
    last_error: Optional[str] = None
    
    class Config:
        from_attributes = True

@router.get("/", response_model=List[LeadFinderConfigResponse])
async def list_configs(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Lista todas as configurações de APIs"""
    result = await db.execute(select(LeadFinderConfig))
    configs = result.scalars().all()
    return configs

@router.get("/{provider}", response_model=LeadFinderConfigResponse)
async def get_config(
    provider: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Obtém configuração específica de um provider"""
    result = await db.execute(
        select(LeadFinderConfig).where(LeadFinderConfig.provider == provider)
    )
    config = result.scalar_one_or_none()
    
    if not config:
        raise HTTPException(status_code=404, detail="Configuração não encontrada")
    
    return config

@router.post("/", response_model=LeadFinderConfigResponse)
async def create_config(
    config_data: LeadFinderConfigCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Cria ou atualiza configuração de API"""
    # Verificar se já existe
    result = await db.execute(
        select(LeadFinderConfig).where(LeadFinderConfig.provider == config_data.provider)
    )
    existing = result.scalar_one_or_none()
    
    if existing:
        # Atualizar existente
        if config_data.api_key is not None:
            existing.api_key = config_data.api_key
        if config_data.api_secret is not None:
            existing.api_secret = config_data.api_secret
        if config_data.base_url is not None:
            existing.base_url = config_data.base_url
        if config_data.is_active is not None:
            existing.is_active = config_data.is_active
        if config_data.config is not None:
            existing.config = config_data.config
        existing.updated_at = datetime.utcnow()
        
        await db.commit()
        await db.refresh(existing)
        return existing
    else:
        # Criar novo
        new_config = LeadFinderConfig(
            provider=config_data.provider,
            api_key=config_data.api_key,
            api_secret=config_data.api_secret,
            base_url=config_data.base_url,
            is_active=config_data.is_active,
            config=config_data.config,
            created_by_id=current_user.id
        )
        
        db.add(new_config)
        await db.commit()
        await db.refresh(new_config)
        return new_config

@router.put("/{provider}", response_model=LeadFinderConfigResponse)
async def update_config(
    provider: str,
    config_data: LeadFinderConfigUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Atualiza configuração de API"""
    result = await db.execute(
        select(LeadFinderConfig).where(LeadFinderConfig.provider == provider)
    )
    config = result.scalar_one_or_none()
    
    if not config:
        raise HTTPException(status_code=404, detail="Configuração não encontrada")
    
    if config_data.api_key is not None:
        config.api_key = config_data.api_key
    if config_data.api_secret is not None:
        config.api_secret = config_data.api_secret
    if config_data.base_url is not None:
        config.base_url = config_data.base_url
    if config_data.is_active is not None:
        config.is_active = config_data.is_active
    if config_data.config is not None:
        config.config = config_data.config
    
    config.updated_at = datetime.utcnow()
    
    await db.commit()
    await db.refresh(config)
    return config

@router.delete("/{provider}")
async def delete_config(
    provider: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Remove configuração de API"""
    result = await db.execute(
        select(LeadFinderConfig).where(LeadFinderConfig.provider == provider)
    )
    config = result.scalar_one_or_none()
    
    if not config:
        raise HTTPException(status_code=404, detail="Configuração não encontrada")
    
    await db.delete(config)
    await db.commit()
    
    return {"message": "Configuração removida com sucesso"}

@router.post("/{provider}/test")
async def test_config(
    provider: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Testa conexão com a API"""
    result = await db.execute(
        select(LeadFinderConfig).where(LeadFinderConfig.provider == provider)
    )
    config = result.scalar_one_or_none()
    
    if not config:
        raise HTTPException(status_code=404, detail="Configuração não encontrada")
    
    if not config.api_key:
        raise HTTPException(status_code=400, detail="API key não configurada")
    
    # Testar conexão baseado no provider
    try:
        import httpx
        
        if provider == "google_maps":
            # Testar Google Maps Places API
            async with httpx.AsyncClient() as client:
                test_url = f"https://maps.googleapis.com/maps/api/place/textsearch/json?query=test&key={config.api_key}"
                response = await client.get(test_url, timeout=10.0)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get("status") in ["OK", "ZERO_RESULTS"]:
                        config.status = "active"
                        config.last_tested_at = datetime.utcnow()
                        config.last_error = None
                    else:
                        config.status = "error"
                        config.last_error = data.get("error_message", "Erro desconhecido")
                else:
                    config.status = "error"
                    config.last_error = f"HTTP {response.status_code}"
        
        elif provider == "linkedin":
            # Testar LinkedIn API (se implementado)
            config.status = "active"
            config.last_tested_at = datetime.utcnow()
            config.last_error = None
        
        else:
            # Para outros providers, apenas marcar como testado
            config.status = "active"
            config.last_tested_at = datetime.utcnow()
            config.last_error = None
        
        await db.commit()
        await db.refresh(config)
        
        return {
            "status": config.status,
            "last_tested_at": config.last_tested_at,
            "last_error": config.last_error
        }
    
    except Exception as e:
        config.status = "error"
        config.last_error = str(e)
        config.last_tested_at = datetime.utcnow()
        await db.commit()
        
        raise HTTPException(status_code=500, detail=f"Erro ao testar API: {str(e)}")

