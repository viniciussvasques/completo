from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from typing import List, Optional
from app.models.api_config import APIConfig
from app.schemas.api_config import APIConfigCreate, APIConfigUpdate, APIConfigResponse
import logging

logger = logging.getLogger(__name__)


class APIConfigService:
    """Serviço para gerenciar configurações de APIs"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_config(self, config_data: APIConfigCreate) -> APIConfigResponse:
        """Criar nova configuração de API"""
        config = APIConfig(**config_data.dict())
        self.db.add(config)
        await self.db.commit()
        await self.db.refresh(config)

        logger.info(f"Created API config for {config.provider}: {config.name}")
        return APIConfigResponse.from_orm(config)

    async def get_configs(self, provider: Optional[str] = None) -> List[APIConfigResponse]:
        """Listar configurações de API"""
        query = select(APIConfig)
        if provider:
            query = query.where(APIConfig.provider == provider)
        query = query.order_by(APIConfig.priority.desc(), APIConfig.created_at.desc())

        result = await self.db.execute(query)
        configs = result.scalars().all()

        return [APIConfigResponse.from_orm(config) for config in configs]

    async def get_config(self, config_id: int) -> Optional[APIConfigResponse]:
        """Obter configuração específica"""
        query = select(APIConfig).where(APIConfig.id == config_id)
        result = await self.db.execute(query)
        config = result.scalar_one_or_none()

        return APIConfigResponse.from_orm(config) if config else None

    async def update_config(self, config_id: int, update_data: APIConfigUpdate) -> Optional[APIConfigResponse]:
        """Atualizar configuração de API"""
        update_dict = {k: v for k, v in update_data.dict().items() if v is not None}

        if not update_dict:
            return await self.get_config(config_id)

        query = (
            update(APIConfig)
            .where(APIConfig.id == config_id)
            .values(**update_dict)
            .returning(APIConfig)
        )

        result = await self.db.execute(query)
        config = result.scalar_one_or_none()

        if config:
            await self.db.commit()
            logger.info(f"Updated API config {config_id}: {config.name}")
            return APIConfigResponse.from_orm(config)

        return None

    async def delete_config(self, config_id: int) -> bool:
        """Deletar configuração de API"""
        query = delete(APIConfig).where(APIConfig.id == config_id)
        result = await self.db.execute(query)

        if result.rowcount > 0:
            await self.db.commit()
            logger.info(f"Deleted API config {config_id}")
            return True

        return False

    async def get_active_configs_by_provider(self) -> dict:
        """Obter configurações ativas agrupadas por provider"""
        query = select(APIConfig).where(APIConfig.is_active == True)
        query = query.order_by(APIConfig.provider, APIConfig.priority.desc())

        result = await self.db.execute(query)
        configs = result.scalars().all()

        grouped = {}
        for config in configs:
            if config.provider not in grouped:
                grouped[config.provider] = []
            grouped[config.provider].append(APIConfigResponse.from_orm(config))

        return grouped
