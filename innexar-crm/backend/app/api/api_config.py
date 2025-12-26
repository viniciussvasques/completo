from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from app.core.database import get_db
from app.services.api_config_service import APIConfigService
from app.schemas.api_config import (
    APIConfigCreate, APIConfigUpdate, APIConfigResponse,
    APIConfigTest, APIConfigTestResponse
)
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/configs", response_model=APIConfigResponse)
async def create_api_config(
    config: APIConfigCreate,
    db: AsyncSession = Depends(get_db)
):
    """Criar nova configuração de API"""
    service = APIConfigService(db)
    return await service.create_config(config)


@router.get("/configs", response_model=List[APIConfigResponse])
async def list_api_configs(
    provider: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Listar configurações de API"""
    service = APIConfigService(db)
    return await service.get_configs(provider)


@router.get("/configs/{config_id}", response_model=APIConfigResponse)
async def get_api_config(
    config_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Obter configuração específica"""
    service = APIConfigService(db)
    config = await service.get_config(config_id)
    if not config:
        raise HTTPException(status_code=404, detail="Configuração não encontrada")
    return config


@router.put("/configs/{config_id}", response_model=APIConfigResponse)
async def update_api_config(
    config_id: int,
    config_update: APIConfigUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Atualizar configuração de API"""
    service = APIConfigService(db)
    config = await service.update_config(config_id, config_update)
    if not config:
        raise HTTPException(status_code=404, detail="Configuração não encontrada")
    return config


@router.delete("/configs/{config_id}")
async def delete_api_config(
    config_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Deletar configuração de API"""
    service = APIConfigService(db)
    deleted = await service.delete_config(config_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Configuração não encontrada")
    return {"message": "Configuração deletada com sucesso"}


@router.get("/configs/active/grouped")
async def get_active_configs_grouped(
    db: AsyncSession = Depends(get_db)
):
    """Obter configurações ativas agrupadas por provider"""
    service = APIConfigService(db)
    return await service.get_active_configs_by_provider()


@router.post("/test", response_model=APIConfigTestResponse)
async def test_api_config(
    test_data: APIConfigTest,
    db: AsyncSession = Depends(get_db)
):
    """Testar configuração de API"""
    import time
    import httpx

    start_time = time.time()

    try:
        # Testar baseado no provider
        if test_data.provider.lower() == "openai":
            base_url = test_data.base_url or "https://api.openai.com/v1"
            headers = {"Authorization": f"Bearer {test_data.api_key}"}
            model = test_data.model or "gpt-3.5-turbo"

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{base_url}/chat/completions",
                    headers=headers,
                    json={
                        "model": model,
                        "messages": [{"role": "user", "content": "Olá"}],
                        "max_tokens": 10
                    },
                    timeout=10.0
                )

        elif test_data.provider.lower() == "groq":
            base_url = test_data.base_url or "https://api.groq.com/openai/v1"
            headers = {"Authorization": f"Bearer {test_data.api_key}"}
            model = test_data.model or "llama3-70b-8192"

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{base_url}/chat/completions",
                    headers=headers,
                    json={
                        "model": model,
                        "messages": [{"role": "user", "content": "Olá"}],
                        "max_tokens": 10
                    },
                    timeout=10.0
                )

        elif test_data.provider.lower() == "anthropic":
            base_url = test_data.base_url or "https://api.anthropic.com"
            headers = {
                "x-api-key": test_data.api_key,
                "anthropic-version": "2023-06-01"
            }
            model = test_data.model or "claude-3-haiku-20240307"

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{base_url}/v1/messages",
                    headers=headers,
                    json={
                        "model": model,
                        "max_tokens": 10,
                        "messages": [{"role": "user", "content": "Olá"}]
                    },
                    timeout=10.0
                )

        elif test_data.provider.lower() == "google":
            base_url = test_data.base_url or "https://generativelanguage.googleapis.com"
            model = test_data.model or "gemini-1.5-flash"

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{base_url}/v1beta/models/{model}:generateContent?key={test_data.api_key}",
                    json={
                        "contents": [{"parts": [{"text": "Olá"}]}],
                        "generationConfig": {"maxOutputTokens": 10}
                    },
                    timeout=10.0
                )

        else:
            return APIConfigTestResponse(
                success=False,
                message=f"Provider {test_data.provider} não suportado para teste"
            )

        response_time = time.time() - start_time

        if response.status_code == 200:
            return APIConfigTestResponse(
                success=True,
                message="API funcionando corretamente",
                model_used=test_data.model,
                response_time=round(response_time, 2)
            )
        else:
            return APIConfigTestResponse(
                success=False,
                message=f"Erro HTTP {response.status_code}: {response.text[:200]}",
                response_time=round(response_time, 2)
            )

    except Exception as e:
        response_time = time.time() - start_time
        return APIConfigTestResponse(
            success=False,
            message=f"Erro de conexão: {str(e)}",
            response_time=round(response_time, 2)
        )
