#!/usr/bin/env python3
"""
Script de inicialização do banco de dados para o sistema de IA Innexar
Cria todas as tabelas necessárias no schema crm_ai
"""

import asyncio
import os
import sys
from pathlib import Path

# Adicionar o diretório pai ao path para importar os módulos
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.database import init_database
from app.core.models import init_models

async def init_database_schema():
    """Inicializa o schema e tabelas do banco de dados"""

    print("🚀 Inicializando banco de dados do sistema de IA Innexar...")

    try:
        # Inicializar conexão com banco
        await init_database()
        print("✅ Conexão com banco estabelecida")

        # Criar tabelas
        await init_models()
        print("✅ Tabelas criadas/atualizadas")

        # Criar índices adicionais para performance
        await create_indexes()
        print("✅ Índices criados")

        # Popular dados iniciais
        await seed_initial_data()
        print("✅ Dados iniciais populados")

        print("\n🎉 Banco de dados inicializado com sucesso!")
        print("\n📋 Resumo:")
        print("- Schema: crm_ai")
        print("- Tabelas: conversations, messages, model_configs, documents, action_logs")
        print("- Índices: Otimizados para performance")
        print("- Dados: Modelos LLM padrão configurados")

    except Exception as e:
        print(f"❌ Erro na inicialização: {e}")
        sys.exit(1)

async def create_indexes():
    """Cria índices adicionais para performance"""
    from app.core.database import get_db

    async with get_db() as db:
        try:
            # Índices adicionais para queries frequentes
            await db.execute("""
                CREATE INDEX IF NOT EXISTS idx_messages_role_created
                ON crm_ai.messages (role, created_at DESC)
            """)

            await db.execute("""
                CREATE INDEX IF NOT EXISTS idx_conversations_status_created
                ON crm_ai.conversations (status, created_at DESC)
            """)

            await db.execute("""
                CREATE INDEX IF NOT EXISTS idx_action_logs_created
                ON crm_ai.action_logs (created_at DESC, action_type)
            """)

            await db.execute("""
                CREATE INDEX IF NOT EXISTS idx_documents_processed
                ON crm_ai.documents (is_processed, created_at DESC)
            """)

        except Exception as e:
            print(f"⚠️ Aviso ao criar índices: {e}")

async def seed_initial_data():
    """Popula dados iniciais"""
    from app.core.database import get_db
    from app.core.models import ModelConfig

    async with get_db() as db:
        try:
            # Verificar se já existem modelos configurados
            result = await db.execute("SELECT COUNT(*) FROM crm_ai.model_configs")
            count = result.scalar()

            if count == 0:
                # Criar modelos padrão
                default_models = [
                    {
                        "provider": "openai",
                        "model_name": "gpt-4o-mini",
                        "display_name": "GPT-4o Mini",
                        "is_active": True,
                        "priority": 10,
                        "temperature": 0.7,
                        "max_tokens": 4000,
                        "capabilities": ["chat"],
                        "context_window": 128000
                    },
                    {
                        "provider": "gemini",
                        "model_name": "gemini-1.5-flash",
                        "display_name": "Gemini 1.5 Flash",
                        "is_active": True,
                        "priority": 5,
                        "temperature": 0.7,
                        "max_tokens": 4000,
                        "capabilities": ["chat"],
                        "context_window": 1000000
                    }
                ]

                for model_data in default_models:
                    # Verificar se API key está disponível
                    api_key_env = {
                        "openai": "OPENAI_API_KEY",
                        "gemini": "GEMINI_API_KEY"
                    }

                    api_key = os.getenv(api_key_env.get(model_data["provider"], ""))
                    if api_key:
                        model_data["api_key"] = api_key

                    model = ModelConfig(**model_data)
                    db.add(model)

                await db.commit()
                print("✅ Modelos LLM padrão criados")

        except Exception as e:
            print(f"⚠️ Aviso ao popular dados iniciais: {e}")

async def main():
    """Função principal"""
    await init_database_schema()

if __name__ == "__main__":
    asyncio.run(main())



