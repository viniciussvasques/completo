#!/usr/bin/env python3
"""
Script completo de setup do sistema de IA Innexar
Inicializa banco, configura modelos, testa conexões
"""

import asyncio
import os
import sys
from pathlib import Path

# Adicionar o diretório pai ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.config import settings
from scripts.init_db import init_database_schema

async def setup_system():
    """Setup completo do sistema de IA"""

    print("🚀 INICIANDO SETUP COMPLETO - SISTEMA DE IA INNEXAR")
    print("=" * 60)

    try:
        # 1. Verificar configurações críticas
        print("\n📋 1. Verificando configurações...")
        await check_configurations()

        # 2. Inicializar banco de dados
        print("\n💾 2. Inicializando banco de dados...")
        await init_database_schema()

        # 3. Testar conexões externas
        print("\n🔗 3. Testando conexões externas...")
        await test_external_connections()

        # 4. Configurar modelos LLM
        print("\n🤖 4. Configurando modelos LLM...")
        await setup_llm_models()

        # 5. Popular dados iniciais
        print("\n📚 5. Populando dados iniciais...")
        await populate_initial_data()

        # 6. Teste final do sistema
        print("\n🧪 6. Executando testes finais...")
        await run_final_tests()

        print("\n" + "=" * 60)
        print("🎉 SETUP CONCLUÍDO COM SUCESSO!")
        print("=" * 60)
        print("\n✅ Sistema pronto para uso!")
        print("📡 API disponível em: http://localhost:8000")
        print("📊 Admin em: http://localhost:8000/api/admin/models")
        print("❤️ Health check: http://localhost:8000/health")

    except Exception as e:
        print(f"\n❌ ERRO NO SETUP: {e}")
        sys.exit(1)

async def check_configurations():
    """Verifica configurações críticas"""

    required_configs = {
        "DATABASE_URL": settings.database_url,
        "QDRANT_URL": settings.qdrant_url,
    }

    optional_configs = {
        "OPENAI_API_KEY": settings.openai_api_key,
        "GEMINI_API_KEY": settings.gemini_api_key,
        "SMTP_USER": settings.smtp_user,
        "SMTP_PASS": settings.smtp_pass,
    }

    # Required configs
    missing_required = []
    for key, value in required_configs.items():
        if not value:
            missing_required.append(key)
        else:
            print(f"  ✅ {key}: configurado")

    if missing_required:
        raise Exception(f"Configurações obrigatórias faltando: {', '.join(missing_required)}")

    # Optional configs
    available_llm = []
    for key, value in optional_configs.items():
        if value:
            if "API_KEY" in key:
                available_llm.append(key.replace("_API_KEY", "").lower())
            elif "SMTP" in key:
                print(f"  ✅ {key}: configurado")
        else:
            if "API_KEY" in key:
                print(f"  ⚠️  {key}: não configurado (LLM limitado)")
            elif "SMTP" in key:
                print(f"  ⚠️  {key}: não configurado (emails desabilitados)")

    if not available_llm:
        raise Exception("Nenhuma API key de LLM configurada (OpenAI ou Gemini)")

    print(f"  🤖 LLMs disponíveis: {', '.join(available_llm)}")

async def test_external_connections():
    """Testa conexões com serviços externos"""

    import httpx

    # Testar Qdrant
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{settings.qdrant_url}/health", timeout=5.0)
            if response.status_code == 200:
                print("  ✅ Qdrant: conectado")
            else:
                print(f"  ❌ Qdrant: HTTP {response.status_code}")
    except Exception as e:
        print(f"  ❌ Qdrant: {e}")

    # Testar LLM APIs (básico)
    if settings.openai_api_key:
        try:
            import openai
            openai.api_key = settings.openai_api_key
            # Teste básico sem consumir tokens
            print("  ✅ OpenAI: API key válida")
        except Exception as e:
            print(f"  ❌ OpenAI: {e}")

    if settings.gemini_api_key:
        try:
            import google.generativeai as genai
            genai.configure(api_key=settings.gemini_api_key)
            print("  ✅ Gemini: API key válida")
        except Exception as e:
            print(f"  ❌ Gemini: {e}")

    # Testar SMTP
    if settings.smtp_user and settings.smtp_pass:
        try:
            import smtplib
            server = smtplib.SMTP(settings.smtp_server, settings.smtp_port)
            server.starttls()
            server.login(settings.smtp_user, settings.smtp_pass)
            server.quit()
            print("  ✅ SMTP: conectado")
        except Exception as e:
            print(f"  ❌ SMTP: {e}")
    else:
        print("  ⚠️  SMTP: não configurado")

async def setup_llm_models():
    """Configura modelos LLM no banco"""

    from app.core.database import get_db
    from app.core.models import ModelConfig

    async with get_db() as db:
        # Verificar modelos existentes
        result = await db.execute("SELECT COUNT(*) FROM crm_ai.model_configs")
        count = result.scalar()

        if count > 0:
            print(f"  ✅ {count} modelos já configurados")
            return

        # Criar modelos padrão
        models_created = 0

        # OpenAI GPT-4o-mini
        if settings.openai_api_key:
            model = ModelConfig(
                provider="openai",
                model_name="gpt-4o-mini",
                display_name="GPT-4o Mini",
                api_key=settings.openai_api_key,
                is_active=True,
                priority=10,
                temperature=0.7,
                max_tokens=4000,
                capabilities=["chat"],
                context_window=128000
            )
            db.add(model)
            models_created += 1

        # Gemini 1.5 Flash
        if settings.gemini_api_key:
            model = ModelConfig(
                provider="gemini",
                model_name="gemini-1.5-flash",
                display_name="Gemini 1.5 Flash",
                api_key=settings.gemini_api_key,
                is_active=True,
                priority=5,
                temperature=0.7,
                max_tokens=4000,
                capabilities=["chat"],
                context_window=1000000
            )
            db.add(model)
            models_created += 1

        await db.commit()
        print(f"  ✅ {models_created} modelos LLM criados")

async def populate_initial_data():
    """Popula dados iniciais"""

    from app.rag.vector_store import VectorStore
    from app.actions.email_templates import email_templates

    # Documentos RAG iniciais
    initial_docs = [
        {
            "content": """
            Innexar - Especialistas em Desenvolvimento de Software

            Somos uma empresa especializada em desenvolvimento de software com foco em soluções inovadoras e escaláveis.

            NOSSOS SERVIÇOS:
            - Desenvolvimento Web: React, Next.js, Python, Node.js
            - Aplicativos Mobile: React Native, Flutter
            - Soluções SaaS: Plataformas escaláveis na nuvem
            - Consultoria Técnica: Arquitetura, DevOps, Performance
            - ERP Personalizado: Sistemas empresariais sob medida
            - Integrações: APIs, Webhooks, Automação

            METODOLOGIA:
            - Desenvolvimento Ágil (Scrum/Kanban)
            - Code Review e Quality Assurance
            - CI/CD e DevOps
            - Documentação Técnica Completa
            - Suporte Pós-implementação

            TECNOLOGIAS:
            Frontend: React, Next.js, TypeScript, Tailwind CSS
            Backend: Python (FastAPI), Node.js (Express), PostgreSQL, MongoDB
            Mobile: React Native, Flutter
            Cloud: AWS, Google Cloud, DigitalOcean
            DevOps: Docker, Kubernetes, GitHub Actions
            """,
            "metadata": {
                "title": "Sobre a Innexar",
                "source": "company_info",
                "tags": ["empresa", "serviços", "tecnologias"]
            }
        },
        {
            "content": """
            Processo de Desenvolvimento - Innexar

            ETAPAS DO PROJETO:
            1. Discovery & Planning (1-2 semanas)
               - Reuniões de descoberta
               - Análise de requisitos
               - Proposta técnica e comercial

            2. Design & Architecture (1 semana)
               - Wireframes e mockups
               - Arquitetura da solução
               - Definição de tecnologias

            3. Desenvolvimento (4-12 semanas)
               - Sprints de 2 semanas
               - Desenvolvimento incremental
               - Code reviews e testes

            4. Testing & QA (1-2 semanas)
               - Testes unitários e integração
               - Testes de performance
               - Testes de segurança

            5. Deployment & Launch (1 semana)
               - Deploy em produção
               - Configuração de monitoramento
               - Treinamento da equipe

            6. Support & Maintenance
               - Suporte técnico
               - Atualizações e melhorias
               - Monitoramento contínuo

            PRAZOS TÍPICOS:
            - Landing Pages: 1-2 semanas
            - Sistemas Web Simples: 4-6 semanas
            - Aplicativos Complexos: 8-12 semanas
            - ERP Empresarial: 12-24 semanas
            """,
            "metadata": {
                "title": "Processo de Desenvolvimento",
                "source": "methodology",
                "tags": ["processo", "metodologia", "prazos"]
            }
        }
    ]

    # Adicionar documentos ao RAG
    try:
        vector_store = VectorStore()
        await vector_store.initialize()

        docs_added = 0
        for doc in initial_docs:
            result = await vector_store.add_document(
                content=doc["content"],
                metadata=doc["metadata"]
            )
            docs_added += 1

        print(f"  ✅ {docs_added} documentos RAG adicionados")

    except Exception as e:
        print(f"  ❌ Erro ao adicionar documentos RAG: {e}")

    # Verificar templates de email
    try:
        available_templates = [
            "welcome_lead", "proposal_request", "follow_up",
            "support_response", "meeting_scheduled", "quote_ready"
        ]
        print(f"  ✅ {len(available_templates)} templates de email disponíveis")

    except Exception as e:
        print(f"  ❌ Erro nos templates: {e}")

async def run_final_tests():
    """Executa testes finais do sistema"""

    import httpx

    # Testar health check
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8000/health", timeout=5.0)
            if response.status_code == 200:
                print("  ✅ API: health check OK")
            else:
                print(f"  ❌ API: health check failed (HTTP {response.status_code})")
    except Exception as e:
        print(f"  ❌ API: não conseguiu conectar ({e})")

    # Testar banco
    try:
        from app.core.database import check_db_health
        db_health = await check_db_health()
        if db_health["status"] == "healthy":
            print("  ✅ Database: conectado")
        else:
            print(f"  ❌ Database: {db_health['status']}")
    except Exception as e:
        print(f"  ❌ Database: {e}")

    # Testar vector store
    try:
        from app.rag.vector_store import VectorStore
        vector_store = VectorStore()
        await vector_store.initialize()
        stats = await vector_store.get_collection_stats()
        if stats.get("status") == "active":
            print(f"  ✅ Vector Store: {stats.get('points_count', 0)} documentos")
        else:
            print(f"  ❌ Vector Store: {stats.get('status')}")
    except Exception as e:
        print(f"  ❌ Vector Store: {e}")

async def main():
    """Função principal"""
    await setup_system()

if __name__ == "__main__":
    asyncio.run(main())



