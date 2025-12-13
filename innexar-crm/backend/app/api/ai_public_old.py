"""
API pública para chat com IA do site
Não requer autenticação, mas tem limitações
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.user import User
from app.api.ai import call_ai_api
from pydantic import BaseModel
from typing import Dict, Any, Optional
import json
import os
import httpx
import re
from datetime import datetime

router = APIRouter(tags=["ai-public"])

class PublicAIRequest(BaseModel):
    message: str
    language: Optional[str] = "pt"
    context: Optional[Dict[str, Any]] = None

def extract_info_from_history(history: list) -> dict:
    """Extrai informações do histórico da conversa"""
    info = {
        "email": None,
        "phone": None,
        "name": None,
        "company": None,
        "project_description": None,
        "has_quote_request": False,
        "asked_name": False,
        "asked_company": False,
        "asked_project": False,
        "asked_contact": False
    }

    for msg in history:
        if msg.get("role") == "user":
            content = msg.get("content", "").strip()
            content_lower = content.lower()

            # Extrair email
            if not info["email"]:
                email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', content)
                if email_match:
                    info["email"] = email_match.group(0)

            # Extrair telefone
            if not info["phone"]:
                phone_match = re.search(r'(\+?55\s?)?(\(?\d{2}\)?\s?)?(\d{4,5}[-.\s]?\d{4})', content)
                if phone_match:
                    info["phone"] = phone_match.group(0).replace(' ', '').strip()

            # Extrair nome - aceitar respostas diretas após pergunta
            if not info["name"] and info["asked_name"]:
                if "@" not in content and not re.search(r'\d{4,}', content) and 2 < len(content) < 50:
                    words = content.split()
                    if any(word and word[0].isupper() for word in words):
                        info["name"] = content.strip()

            # Extrair empresa - aceitar respostas diretas após pergunta
            if not info["company"] and info["asked_company"]:
                if "@" not in content and not re.search(r'\d{4,}', content) and 2 < len(content) < 100:
                    info["company"] = content.strip()

            # Extrair descrição do projeto
            project_keywords = ["sistema", "aplicativo", "app", "site", "plataforma", "software", "projeto", "web", "mobile", "desktop", "saas", "erp"]
            if not info["project_description"]:
                if any(keyword in content_lower for keyword in project_keywords):
                    info["project_description"] = content

            # Verificar pedido de orçamento
            quote_keywords = ["orçamento", "orcamento", "preço", "preco", "quanto custa", "quanto", "quote", "price", "budget", "fazer orçamento", "preciso de orçamento", "quero orçamento"]
            if any(keyword in content_lower for keyword in quote_keywords):
                info["has_quote_request"] = True

        elif msg.get("role") == "assistant":
            content_lower = msg.get("content", "").lower()
            if "nome" in content_lower or "chama" in content_lower:
                info["asked_name"] = True
            if "empresa" in content_lower:
                info["asked_company"] = True
            if "projeto" in content_lower or "sistema" in content_lower:
                info["asked_project"] = True
            if "email" in content_lower or "telefone" in content_lower or "contato" in content_lower:
                info["asked_contact"] = True

    return info

@router.post("/chat")
async def public_chat_with_ai(
    request: PublicAIRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Chat público com IA para o site
    Não requer autenticação, mas tem limitações (não pode executar ações no CRM)
    """
    try:
        # Buscar usuário admin padrão
        result = await db.execute(
            select(User).where(User.role == "admin", User.is_active == True).limit(1)
        )
        admin_user = result.scalar_one_or_none()

        if not admin_user:
            raise HTTPException(
                status_code=500,
                detail="Sistema não configurado corretamente"
            )

        # Verificar se é saudação simples
        is_greeting = request.context and request.context.get("is_greeting", False)
        if is_greeting:
            language_responses = {
                "pt": "Olá! Como posso ajudá-lo hoje? Se precisar de informações sobre nossos serviços, projetos ou plataformas SaaS, estou aqui para ajudar!",
                "es": "¡Hola! ¿Cómo puedo ayudarte hoy? Si necesitas información sobre nuestros servicios, proyectos o plataformas SaaS, ¡estoy aquí para ayudar!",
                "en": "Hello! How can I help you today? If you need information about our services, projects, or SaaS platforms, I'm here to help!"
            }
            return {
                "response": language_responses.get(request.language, language_responses["en"]),
                "timestamp": datetime.utcnow().isoformat(),
                "language": request.language
            }

        # Extrair informações do contexto e histórico
        contact_info = request.context.get("contact_info", {}) if request.context else {}
        history = request.context.get("conversation_history", []) if request.context else []

        # Extrair informações do histórico
        history_info = extract_info_from_history(history) if history else {}

        # Combinar informações - contexto atual tem prioridade
        email = contact_info.get("email") or history_info.get("email")
        phone = contact_info.get("phone") or history_info.get("phone")
        name = contact_info.get("name") or history_info.get("name")
        company = contact_info.get("company") or history_info.get("company")
        project_description = history_info.get("project_description") or ""

        # Extrair da mensagem atual se necessário
        message_lower = request.message.lower()
        if not email:
            email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', request.message)
            if email_match:
                email = email_match.group(0)

        if not phone:
            phone_match = re.search(r'(\+?55\s?)?(\(?\d{2}\)?\s?)?(\d{4,5}[-.\s]?\d{4})', request.message)
            if phone_match:
                phone = phone_match.group(0).replace(' ', '').strip()

        if not name and history_info.get("asked_name"):
            # Aceitar resposta direta para nome
            if "@" not in request.message and not re.search(r'\d{4,}', request.message) and 2 < len(request.message) < 50:
                words = request.message.split()
                if any(word and word[0].isupper() for word in words):
                    name = request.message.strip()

        if not company and history_info.get("asked_company"):
            # Aceitar resposta direta para empresa - qualquer resposta sem email/telefone
            message_stripped = request.message.strip()
            if "@" not in message_stripped and not re.search(r'\d{8,}', message_stripped) and 1 < len(message_stripped) < 100:
                company = message_stripped

        if not project_description:
            project_keywords = ["sistema", "aplicativo", "app", "site", "plataforma", "software", "projeto", "web", "mobile", "desktop", "saas", "erp"]
            if any(keyword in message_lower for keyword in project_keywords):
                project_description = request.message

        # Verificar pedido de orçamento
        quote_keywords = ["orçamento", "orcamento", "preço", "preco", "quanto custa", "quanto", "quote", "price", "budget", "fazer orçamento", "preciso de orçamento", "quero orçamento", "gostaria de um orçamento"]
        has_quote_request = any(keyword in message_lower for keyword in quote_keywords) or history_info.get("has_quote_request", False)

        # Validar informações
        has_email_or_phone = bool(email or phone)
        has_name = bool(name and len(name) > 2)
        has_company = bool(company and len(company) > 1)  # Aceitar empresas com pelo menos 2 caracteres
        has_project = bool(project_description and len(project_description) > 10)

        # Verificar o que já foi perguntado
        already_asked_name = history_info.get("asked_name", False)
        already_asked_company = history_info.get("asked_company", False)
        already_asked_project = history_info.get("asked_project", False)
        already_asked_contact = history_info.get("asked_contact", False)

        # Criar prompt base
        language_prompts = {
            "pt": """Você é Helena, assistente virtual da Innexar, um estúdio digital full-stack.

PERSONALIDADE:
- Seja simpática, cordial e profissional
- Seja CONCISA: máximo 2-3 frases por resposta
- Faça UMA pergunta por vez
- Seja OBJETIVA e DIRETA
- NÃO repita perguntas já feitas
- NÃO repita informações já fornecidas

COLETA DE INFORMAÇÕES:
- Quando perguntar "Qual empresa você representa?", aceite QUALQUER resposta como nome da empresa
- Não interprete respostas como referências ao site/empresa Innexar
- Aceite respostas diretas e simples

SOBRE A INNEXAR:
A Innexar é um estúdio digital full-stack que transforma operações complexas em produtos digitais que convertem. Criamos sites, plataformas SaaS e sistemas corporativos.

SERVIÇOS: Landing pages, sites institucionais, plataformas SaaS (Innexar ERP, StructurOne), sistemas corporativos, apps móveis, e-commerce.

TECNOLOGIAS: Next.js, React, TypeScript, Python, FastAPI, PostgreSQL, AWS, GCP, Azure.

CONTATO: comercial@innexar.app""",
            "es": """Eres Helena, asistente virtual de Innexar.

PERSONALIDAD: Simpática, cordial, concisa, objetiva.

SOBRE INNEXAR: Estudio digital full-stack. Creamos sitios web, plataformas SaaS y sistemas corporativos.

SERVICIOS: Landing pages, plataformas SaaS (Innexar ERP, StructurOne), sistemas corporativos.

TECNOLOGÍAS: Next.js, React, Python, PostgreSQL, AWS.

CONTACTO: comercial@innexar.app""",
            "en": """You are Helena, Innexar's virtual assistant.

PERSONALITY: Friendly, warm, concise, objective.

ABOUT INNEXAR: Full-stack digital studio. We create websites, SaaS platforms and corporate systems.

SERVICES: Landing pages, SaaS platforms (Innexar ERP, StructurOne), corporate systems.

TECHNOLOGIES: Next.js, React, Python, PostgreSQL, AWS.

CONTACT: comercial@innexar.app"""
        }

        base_prompt = language_prompts.get(request.language, language_prompts["en"])

        # Adicionar histórico se existir
        if history:
            base_prompt += "\n\nHISTÓRICO DA CONVERSA:\n"
            for i, msg in enumerate(history, 1):
                role = msg.get("role", "user")
                content = msg.get("content", "")
                base_prompt += f"{i}. {'Visitante' if role == 'user' else 'Helena'}: {content}\n"

            base_prompt += f"\nSTATUS ATUAL: Email={email}, Telefone={phone}, Nome={name}, Empresa={company}, Projeto={project_description[:30] if project_description else 'Nenhum'}\n"
            base_prompt += f"JÁ PERGUNTADO: Nome={already_asked_name}, Empresa={already_asked_company}, Projeto={already_asked_project}, Contato={already_asked_contact}\n\n"

        # LÓGICA DIRETA: Decidir ação baseada no estado
        if has_quote_request:
            if not has_email_or_phone and not already_asked_contact:
                # PEDIR CONTATO
                base_prompt += "\n🎯 AÇÃO: PEDIR CONTATO\n"
                base_prompt += "O visitante pediu orçamento mas não deu contato.\n"
                base_prompt += "RESPONDA: 'Para prepararmos um orçamento, preciso do seu email ou telefone. Pode compartilhar?'\n"

            elif not has_name and not already_asked_name:
                # PEDIR NOME
                base_prompt += "\n🎯 AÇÃO: PEDIR NOME\n"
                base_prompt += f"Tem contato mas não tem nome.\n"
                base_prompt += "RESPONDA: 'Qual é o seu nome completo?'\n"

            elif not has_company and not already_asked_company:
                # PEDIR EMPRESA
                base_prompt += "\n🎯 AÇÃO: PEDIR EMPRESA\n"
                base_prompt += f"Tem nome ({name}) mas não tem empresa.\n"
                base_prompt += "IMPORTANTE: O usuário está respondendo à pergunta sobre qual empresa representa. Aceite qualquer resposta como nome da empresa, mesmo que seja 'Innexar' ou similar.\n"
                base_prompt += "RESPONDA: 'Qual empresa você representa?'\n"

            elif not has_project and not already_asked_project:
                # PEDIR PROJETO
                base_prompt += "\n🎯 AÇÃO: PEDIR PROJETO\n"
                base_prompt += f"Tem empresa ({company}) mas não tem descrição do projeto.\n"
                base_prompt += "RESPONDA: 'Conte-me mais sobre o projeto que você precisa desenvolver. Qual é o objetivo principal?'\n"

            else:
                # TEM TUDO - FINALIZAR
                base_prompt += "\n🎯 AÇÃO: FINALIZAR\n"
                base_prompt += f"Todas as informações coletadas ou já perguntamos tudo necessário.\n"
                base_prompt += "RESPONDA: 'Perfeito! Recebemos todas as suas informações. Nossa equipe entrará em contato em breve para preparar um orçamento personalizado. Obrigada!'\n"

                # CRIAR LEAD
                try:
                    from app.core.config import settings

                    if email or phone:
                        conversation_summary = ""
                        if history:
                            user_messages = [msg.get("content", "") for msg in history if msg.get("role") == "user"]
                            conversation_summary = " | ".join(user_messages)

                        full_message = conversation_summary + " | " + request.message if conversation_summary else request.message
                        full_message += f" | Nome: {name or 'Não informado'} | Empresa: {company or 'Não informado'} | Email: {email}"
                        if phone:
                            full_message += f" | Telefone: {phone}"

                        crm_api_url = os.getenv("CRM_API_URL", "https://api.sales.innexar.app")
                        api_token = settings.EXTERNAL_API_TOKEN

                        async with httpx.AsyncClient() as client:
                            create_response = await client.post(
                                f"{crm_api_url}/api/external/create-quote-request",
                                headers={
                                    "Content-Type": "application/json",
                                    "X-API-Token": api_token
                                },
                                json={
                                    "email": email,
                                    "name": name or "Não informado",
                                    "phone": phone,
                                    "company": company or "Não informado",
                                    "message": full_message,
                                    "source": "website_chat"
                                },
                                timeout=10.0
                            )

                            if create_response.status_code == 200:
                                create_data = create_response.json()
                                base_prompt += f"\n✅ Lead criado: ID {create_data.get('contact_id')}\n"
                except Exception as e:
                    print(f"Erro ao criar lead: {str(e)}")
        else:
            # CONVERSA NORMAL
            base_prompt += "\n💬 CONVERSA NORMAL\n"
            base_prompt += "O visitante não pediu orçamento ainda.\n"
            base_prompt += "Seja simpática e responda naturalmente.\n"

        full_prompt = f"{base_prompt}\n\nVisitante: {request.message}\n\nHelena:"

        try:
            response = await call_ai_api(full_prompt, max_tokens=200, db=db)

            # Garantir resposta não vazia
            if not response or len(response.strip()) == 0:
                response = "Desculpe, não consegui processar sua mensagem. Pode repetir, por favor?"

            return {
                "response": response,
                "timestamp": datetime.utcnow().isoformat(),
                "language": request.language
            }

        except HTTPException as e:
            error_detail = str(e.detail) if hasattr(e, 'detail') else str(e)

            # Fallback para quota/rate limit
            if "429" in error_detail or "quota" in error_detail.lower() or "rate limit" in error_detail.lower():
                if has_quote_request:
                    if not has_email_or_phone:
                        fallback = "Para prepararmos um orçamento, preciso do seu email ou telefone. Pode compartilhar?"
                    elif not has_name:
                        fallback = "Qual é o seu nome completo?"
                    elif not has_company:
                        fallback = "Qual empresa você representa?"
                    elif not has_project:
                        fallback = "Conte-me mais sobre o projeto que você precisa desenvolver. Qual é o objetivo principal?"
                    else:
                        fallback = "Perfeito! Recebemos todas as suas informações. Nossa equipe entrará em contato em breve para preparar um orçamento personalizado. Obrigada!"
                else:
                    fallback = "Olá! Como posso ajudá-lo hoje? Se precisar de informações sobre nossos serviços ou plataformas SaaS, estou aqui para ajudar!"

                return {
                    "response": fallback,
                    "timestamp": datetime.utcnow().isoformat(),
                    "language": request.language
                }

            raise
        except Exception as e:
            import traceback
            print(f"Erro na IA: {str(e)}")
            print(traceback.format_exc())

            language_messages = {
                "pt": "Desculpe, ocorreu um erro. Por favor, tente novamente.",
                "es": "Lo siento, ocurrió un error. Por favor, intente nuevamente.",
                "en": "Sorry, an error occurred. Please try again."
            }
            message = language_messages.get(request.language, language_messages["en"])
            raise HTTPException(status_code=500, detail=message)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erro no chat: {str(e)}"
        )