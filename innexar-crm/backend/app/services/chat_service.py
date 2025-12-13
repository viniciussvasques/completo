"""
Serviço para gerenciamento de sessões de chat
"""
import uuid
import logging
from typing import Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from app.models.chat_session import ChatSession, ChatSessionState
from app.core.ai_prompts import get_state_specific_prompt, extract_actions_from_response
from app.models.ai_chat import AIChatMessage
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.ai import call_ai_api
import re

class ChatService:
    """Serviço para gerenciar sessões de chat"""

    logger = logging.getLogger(__name__)

    @staticmethod
    async def get_or_create_session(session_id: str, db: AsyncSession) -> ChatSession:
        """Busca ou cria uma sessão de chat"""
        # Tenta encontrar sessão existente
        result = await db.execute(
            select(ChatSession).where(ChatSession.session_id == session_id)
        )
        session = result.scalar_one_or_none()

        if session:
            return session

        # Cria nova sessão
        new_session = ChatSession(
            session_id=session_id,
            state=ChatSessionState.SAUDACAO.value,
            collected_data={},
            conversation_history=[]
        )

        try:
            db.add(new_session)
            await db.commit()
            await db.refresh(new_session)
        except Exception as e:
            try:
                await db.rollback()
            except Exception:
                pass
            ChatService.logger.exception("Erro ao criar nova sessão de chat: %s", e)
            raise

        return new_session

    @staticmethod
    def generate_session_id() -> str:
        """Gera um ID único para sessão"""
        return str(uuid.uuid4())

    @staticmethod
    def analyze_message_intent(message: str, session: ChatSession) -> Dict[str, Any]:
        """Analisa a intenção da mensagem do usuário"""
        message_lower = message.lower().strip()

        # Análise SIMPLIFICADA - deixar a IA da API decidir
        intent = {
            "has_greeting": any(word in message_lower for word in ["oi", "ola", "bom dia", "boa tarde", "boa noite", "hello", "hi"]),
            "has_quote_request": any(word in message_lower for word in ["orçamento", "orcamento", "preço", "preco", "quote", "cotação", "cotacao", "valor", "orçar", "precificar"]),
            "has_service_question": True,  # Deixar a IA decidir se é pergunta sobre serviços
            "has_contact_info": False,
            "has_name": False,
            "has_company": False,
            "extracted_data": {}
        }

        # Extrair email
        email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', message)
        if email_match:
            intent["has_contact_info"] = True
            intent["extracted_data"]["email"] = email_match.group(0)

        # Extrair telefone
        phone_match = re.search(r'(\+?55\s?)?(\(?\d{2}\)?\s?)?(\d{4,5}[-.\s]?\d{4})', message)
        if phone_match:
            intent["has_contact_info"] = True
            intent["extracted_data"]["phone"] = phone_match.group(0).replace(' ', '').strip()

        # Verificar se forneceu nome (se foi perguntado)
        if session.get_collected_data("asked_name") and not session.has_data("name"):
            # Se a mensagem parece um nome (não contém @, não é muito curta)
            if len(message.split()) >= 2 and "@" not in message and len(message) > 3:
                intent["has_name"] = True
                intent["extracted_data"]["name"] = message.strip()

        # Verificar se forneceu empresa (se foi perguntado)
        if session.get_collected_data("asked_company") and not session.has_data("company"):
            if len(message) > 1 and len(message) < 100 and "@" not in message:
                intent["has_company"] = True
                intent["extracted_data"]["company"] = message.strip()

        return intent

    @staticmethod
    def determine_next_state(current_state: str, intent: Dict[str, Any], session: ChatSession) -> str:
        """Determina próximo estado baseado na intenção e estado atual"""

        state_transitions = {
            ChatSessionState.SAUDACAO.value: {
                "quote_request": ChatSessionState.COLETA_LEAD.value,
                "service_question": ChatSessionState.CONVERSA_GERAL.value,
                "default": ChatSessionState.SAUDACAO.value
            },
            ChatSessionState.COLETA_LEAD.value: {
                "has_all_contact": ChatSessionState.DESCOBERTA_NECESSIDADE.value,
                "default": ChatSessionState.COLETA_LEAD.value
            },
            ChatSessionState.DESCOBERTA_NECESSIDADE.value: {
                "default": ChatSessionState.APRESENTACAO_SOLUCAO.value
            },
            ChatSessionState.APRESENTACAO_SOLUCAO.value: {
                "quote_request": ChatSessionState.ORCAMENTO.value,
                "default": ChatSessionState.APRESENTACAO_SOLUCAO.value
            },
            ChatSessionState.ORCAMENTO.value: {
                "default": ChatSessionState.FECHAMENTO.value
            },
            ChatSessionState.FECHAMENTO.value: {
                "default": ChatSessionState.POS_VENDA.value
            }
        }

        current_transitions = state_transitions.get(current_state, {})

        # PRIORIDADE 1: Se é saudação, resetar para saudação (exceto se já está avançado no funil)
        if intent.get("has_greeting") and current_state not in [ChatSessionState.COLETA_LEAD.value, ChatSessionState.DESCOBERTA_NECESSIDADE.value, ChatSessionState.APRESENTACAO_SOLUCAO.value, ChatSessionState.ORCAMENTO.value]:
            return ChatSessionState.SAUDACAO.value

        # IA DA API CONTROLA TUDO - Não forçar nenhuma transição
        # A inteligência artificial sabe melhor quando e como guiar a conversa
        return current_state

        return current_transitions.get("default", current_state)

    @staticmethod
    def generate_response(session: ChatSession, user_message: str) -> str:
        """Gera resposta baseada no estado e histórico"""

        state = session.state
        collected_data = session.get_collected_data()

        # Respostas baseadas no estado
        responses = {
            ChatSessionState.SAUDACAO.value: {
                "default": "Olá! Sou Helena, atendente virtual da Innexar. Como posso ajudá-lo hoje? Se precisar de informações sobre desenvolvimento de software, plataformas SaaS ou consultoria digital, estou aqui para ajudar!",
                "with_quote": "Olá! Sou Helena, da Innexar. Posso ajudar com seu orçamento. Para isso, preciso do seu email ou telefone. Pode compartilhar?",
                "casual_response": "Que bom! Estou aqui para ajudar. Em que posso ser útil hoje? Podemos conversar sobre desenvolvimento de software, plataformas SaaS, consultoria digital, ou qualquer outra necessidade tecnológica.",
                "follow_up": "Perfeito! Como posso ajudar você hoje? Se tiver dúvidas sobre nossos serviços, projetos ou quiser um orçamento, é só falar!"
            },

            ChatSessionState.COLETA_LEAD.value: {
                "need_email": "Para prepararmos um orçamento personalizado, preciso do seu email ou telefone. Pode compartilhar?",
                "need_name": "Qual é o seu nome completo?",
                "need_company": "Qual empresa você representa?",
                "need_phone": "Pode me informar seu telefone para contato?"
            },

            ChatSessionState.DESCOBERTA_NECESSIDADE.value: {
                "default": "Entendi! Conte-me mais sobre seu projeto. Que tipo de solução você precisa? É um sistema web, aplicativo mobile, plataforma SaaS ou algo específico?",
                "web_system": "Perfeito! Sistemas web são nossa especialidade. Que funcionalidades específicas você precisa? Por exemplo: dashboard administrativo, sistema de usuários, integração com APIs, e-commerce, ou algo mais específico?",
                "mobile_app": "Excelente! Aplicativos mobile podem revolucionar seu negócio. É para iOS e Android, ou focado em uma plataforma? Que recursos principais você imagina: notificações push, geolocalização, pagamentos integrados, ou outros?",
                "saas_platform": "Plataformas SaaS são ideais para escalabilidade! Que tipo de usuários terá acesso? Você já tem uma ideia do número de usuários simultâneos? Precisa de funcionalidades como multi-tenancy, analytics, ou integrações específicas?",
                "follow_up": "Para preparar uma proposta mais precisa, posso perguntar: qual é o público-alvo da sua solução? Você já tem alguma tecnologia específica em mente (React, Vue, Angular, Node.js, Python, etc.)? E qual é o prazo ideal para o projeto?"
            },

            ChatSessionState.APRESENTACAO_SOLUCAO.value: {
                "default": "Perfeito! A Innexar tem experiência em desenvolver exatamente esse tipo de solução. Trabalhamos com tecnologias modernas como React, Next.js, Node.js e Python. Gostaria que eu prepare um orçamento personalizado?",
                "web_focus": "Para sistemas web, oferecemos soluções completas com React/Next.js no frontend e Node.js/Python no backend. Podemos incluir bancos de dados PostgreSQL/MongoDB, autenticação JWT, e integrações com APIs. Interessado em uma demonstração das possibilidades?",
                "mobile_focus": "Em mobile, desenvolvemos apps nativos e híbridos com React Native ou Flutter. Integramos com notificações push, geolocalização, pagamentos (Stripe, PagSeguro), e podemos publicar nas lojas automaticamente. Qual plataforma tem prioridade para você?",
                "saas_focus": "Para SaaS, implementamos arquitetura cloud-ready com AWS/Azure, microsserviços, e escalabilidade automática. Incluímos dashboards analíticos, sistemas de cobrança recorrentes, e multi-tenancy. Podemos começar com um MVP para validar o conceito?"
            },

            ChatSessionState.ORCAMENTO.value: {
                "default": "Excelente! Vou criar um orçamento personalizado para você. Nossa equipe entrará em contato em breve. Enquanto isso, pode me contar mais detalhes sobre o projeto?"
            },

            ChatSessionState.FECHAMENTO.value: {
                "default": "Perfeito! Recebemos todas as suas informações. Nossa equipe comercial entrará em contato nas próximas 24 horas com uma proposta detalhada. Alguma dúvida específica que posso esclarecer agora?"
            },

            ChatSessionState.POS_VENDA.value: {
                "default": "Obrigada pelo contato! Estamos preparando sua proposta. Enquanto isso, posso ajudar com alguma informação sobre nossos processos ou tecnologias?"
            },

            ChatSessionState.CONVERSA_GERAL.value: {
                "default": "Claro! A Innexar oferece desenvolvimento completo de software: sites institucionais, sistemas web, aplicativos mobile e plataformas SaaS. Temos experiência em React, Next.js, Node.js, Python e bancos de dados modernos. Gostaria de saber mais sobre algum serviço específico?"
            }
        }

        state_responses = responses.get(state, {"default": "Como posso ajudá-lo?"})

        # Lógica específica baseada nos dados coletados
        if state == ChatSessionState.COLETA_LEAD.value:
            # Verificar se tem todos os dados necessários
            has_all_data = (
                session.has_data("name") and
                session.has_data("email") and
                session.has_data("phone") and
                session.has_data("company")
            )

            if has_all_data:
                # Todos os dados coletados - finalizar coleta e ir para próxima etapa
                return "Perfeito! Recebemos todas as suas informações. Nossa equipe entrará em contato em breve para preparar um orçamento personalizado. Obrigada!"

            # Ainda faltam dados
            if not session.has_data("email") and not session.has_data("phone"):
                return state_responses["need_email"]
            elif not session.has_data("name"):
                return state_responses["need_name"]
            elif not session.has_data("company"):
                return state_responses["need_company"]
            elif not session.has_data("phone"):
                return state_responses["need_phone"]

        # RESPOSTAS SIMPLIFICADAS - deixar IA da API controlar o conteúdo
        # Só usar respostas básicas quando necessário
        if state == ChatSessionState.SAUDACAO.value:
            user_lower = user_message.lower()

            # Se o usuário já mencionou orçamento explicitamente
            if "orçamento" in user_lower or "orcamento" in user_lower or session.quote_requested:
                return state_responses["with_quote"]

            # Se a mensagem do usuário já contém informação relevante (projeto, saas, web, app),
            # evitar repetir a saudação completa e devolver uma resposta de seguimento mais direta.
            project_keywords = ["web", "site", "sistema", "app", "mobile", "saas", "plataforma", "automação", "automacao"]
            if any(k in user_lower for k in project_keywords) or len(user_message.split()) > 6:
                return state_responses.get("casual_response", "Como posso ajudar?")

            # Se já houve uma resposta do assistente nesta sessão, não repetir a saudação completa.
            assistant_msgs = [m.get('content', '') for m in (session.conversation_history or []) if m.get('role') == 'assistant']
            if assistant_msgs:
                # Se a última assistência foi a saudação padrão, enviar uma pergunta curta de follow-up
                last_assist = assistant_msgs[-1].strip()
                if last_assist and last_assist == state_responses.get("default", "").strip():
                    return state_responses.get("follow_up", "Posso ajudar com algo mais?")
                # Caso contrário, usar uma resposta curta e direta
                return state_responses.get("follow_up", "Como posso ajudar?")

            # Primeira vez: enviar saudação completa
            return state_responses["default"]

        elif state == ChatSessionState.DESCOBERTA_NECESSIDADE.value:
            # Após algumas interações, passar para apresentação de solução
            conversation_length = len(session.conversation_history) if session.conversation_history else 0
            if conversation_length > 6:  # Após algumas trocas, apresentar solução
                return "Perfeito! A Innexar tem experiência em desenvolver exatamente esse tipo de solução. Trabalhamos com tecnologias modernas como React, Next.js, Node.js e Python. Gostaria que eu prepare um orçamento personalizado?"

            # Escolher resposta baseada no tipo de projeto mencionado
            user_msg_lower = user_message.lower()
            if "web" in user_msg_lower or "site" in user_msg_lower or "sistema" in user_msg_lower:
                return state_responses["web_system"]
            elif "mobile" in user_msg_lower or "app" in user_msg_lower or "aplicativo" in user_msg_lower:
                return state_responses["mobile_app"]
            elif "saas" in user_msg_lower or "plataforma" in user_msg_lower:
                return state_responses["saas_platform"]
            elif len(collected_data) > 0:  # Já teve interação anterior
                return state_responses["follow_up"]
            else:
                return state_responses["default"]

        elif state == ChatSessionState.APRESENTACAO_SOLUCAO.value:
            # Escolher apresentação baseada no tipo de solução
            user_msg_lower = user_message.lower()
            if "web" in user_msg_lower or "sistema" in user_msg_lower:
                return state_responses["web_focus"]
            elif "mobile" in user_msg_lower or "app" in user_msg_lower:
                return state_responses["mobile_focus"]
            elif "saas" in user_msg_lower or "plataforma" in user_msg_lower:
                return state_responses["saas_focus"]
            else:
                return state_responses["default"]

        return state_responses["default"]

    @staticmethod
    async def process_actions(actions: list, session: ChatSession, db: AsyncSession) -> Dict[str, Any]:
        """Processa ações extraídas da resposta da IA"""
        results = {}

        for action in actions:
            # Validate action before execution
            ok, reason = ChatService.validate_action(action)
            if not ok:
                ChatService.logger.warning("Skipping invalid action: %s", reason)
                results.setdefault('skipped', []).append({"action": action, "reason": reason})
                # mark for human review in results
                continue
            action_type = action.get("type")
            # Os dados estão diretamente na ação, não em uma chave "data"
            data = {k: v for k, v in action.items() if k != "type"}

            if action_type == "create_lead":
                # Criar lead via API externa
                results["create_lead"] = await ChatService._create_lead_via_api(data, db)

            elif action_type == "create_quote":
                # Criar orçamento
                results["create_quote"] = await ChatService._create_quote_via_api(data, session, db)

            elif action_type == "schedule_meeting":
                # Agendar reunião
                results["schedule_meeting"] = await ChatService._schedule_meeting_via_api(data)

            elif action_type == "send_email":
                # Enviar email
                results["send_email"] = await ChatService._send_email_via_api(data, db)

            elif action_type == "open_ticket":
                # Abrir ticket de suporte
                results["open_ticket"] = await ChatService._open_ticket_via_api(data, db)

            elif action_type == "send_email":
                # Enviar email
                results["send_email"] = await ChatService._send_email_via_api(data)

            elif action_type == "open_ticket":
                # Abrir ticket de suporte
                results["open_ticket"] = await ChatService._open_ticket_via_api(data)

        return results

    @staticmethod
    async def _create_lead_via_api(data: Dict[str, Any]) -> Dict[str, Any]:
        """Cria lead via API interna do CRM"""
        try:
            # Usar httpx para fazer chamada interna
            import httpx
            import os

            crm_api_url = "http://backend:8000"  # URL interna do container
            from app.core.config import settings
            # Prefer token from DB when available
            api_token = settings.EXTERNAL_API_TOKEN
            try:
                api_token = await ChatService._get_api_token(db)
            except Exception:
                # fallback to settings
                pass

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{crm_api_url}/api/external/web-to-lead",
                    headers={"X-API-Token": api_token},
                    json={
                        "name": data.get("name"),
                        "email": data.get("email"),
                        "phone": data.get("phone"),
                        "company": data.get("company"),
                        "message": data.get("message"),
                        "source": data.get("source", "website_chat")
                    },
                    timeout=10.0
                )

                if response.status_code == 200:
                    return {"status": "success", "lead_id": response.json().get("lead_id", "created")}
                else:
                    return {"status": "error", "detail": f"HTTP {response.status_code}"}

        except Exception as e:
            return {"status": "error", "detail": str(e)}

    @staticmethod
    async def _create_quote_via_api(data: Dict[str, Any], session: ChatSession) -> Dict[str, Any]:
        """Cria oportunidade via API interna do CRM"""
        try:
            import httpx
            import os

            crm_api_url = "http://backend:8000"
            from app.core.config import settings
            api_token = settings.EXTERNAL_API_TOKEN
            try:
                api_token = await ChatService._get_api_token(db)
            except Exception:
                pass

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{crm_api_url}/api/external/create-quote-request",
                    headers={"X-API-Token": api_token},
                    json={
                        "contact_email": data.get("contact_email"),
                        "project_description": data.get("project_description"),
                        "value": data.get("value"),
                        "stage": data.get("stage", "qualificacao")
                    },
                    timeout=10.0
                )

                if response.status_code == 200:
                    return {"status": "success", "quote_id": response.json().get("opportunity_id", "created")}
                else:
                    return {"status": "error", "detail": f"HTTP {response.status_code}"}

        except Exception as e:
            return {"status": "error", "detail": str(e)}

    @staticmethod
    async def _schedule_meeting_via_api(data: Dict[str, Any]) -> Dict[str, Any]:
        """Agenda reunião via API"""
        # Implementação será feita quando integrarmos
        return {"status": "success", "meeting_id": "mock_id"}

    @staticmethod
    def validate_session_data(session: ChatSession) -> Dict[str, Any]:
        """Valida dados coletados na sessão"""
        errors = []
        warnings = []

        data = session.get_collected_data()

        # Validações básicas
        if data.get("email") and not re.match(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', data["email"]):
            errors.append("Email inválido")

        if data.get("phone") and not re.match(r'(\+?55\s?)?(\(?\d{2}\)?\s?)?(\d{4,5}[-.\s]?\d{4})', data["phone"]):
            errors.append("Telefone inválido")

        if data.get("name") and len(data["name"].strip()) < 2:
            errors.append("Nome muito curto")

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings
        }

    @staticmethod
    async def validate_and_correct_ai_response(response: str, session: ChatSession, db: Optional[AsyncSession] = None) -> str:
        """Valida e corrige resposta da IA baseada em regras de negócio.
        Se detectar repetição, tenta gerar uma variação chamando o provedor novamente.
        """
        corrected_response = response

        def _normalize_text(s: str) -> str:
            import string
            if not s:
                return ""
            s2 = s.lower()
            # remove punctuation
            s2 = s2.translate(str.maketrans('', '', string.punctuation))
            # normalize whitespace
            s2 = ' '.join(s2.split())
            # remove common filler words that cause false negatives in repetition detection
            stop_words = ['por favor', 'agora', 'ja', 'já', 'recebi', 'seus', 'dados', 'contato', 'cliente', 'perfeito', 'entendido', 'obrigado']
            for w in stop_words:
                s2 = s2.replace(w, '')
            s2 = ' '.join(s2.split())
            return s2.strip()

        # Se a sessão já foi saudada, evitar que a IA reenvie a saudação completa
        try:
            if session.get_collected_data().get("greeted"):
                low_norm = _normalize_text(corrected_response or "")
                # padrões comuns de saudação completa que a IA costuma usar (normalizados)
                greeting_patterns = [
                    _normalize_text("olá bem-vindo"),
                    _normalize_text("olá bem-vinda"),
                    _normalize_text("olá sou helena"),
                    _normalize_text("recebi seus dados de contato"),
                    _normalize_text("ja tenho seus dados"),
                    _normalize_text("obrigado pelo contato"),
                ]
                for g in greeting_patterns:
                    if g and low_norm.startswith(g):
                        corrected_response = "Obrigado pelo retorno. Como posso ajudar no seu projeto?"
                        break
        except Exception:
            # Não falhar por causa dessa proteção
            pass

        # Diagnostic: mostrar histórico recente para ajudar a entender por que a deduplicação não dispara
        try:
            history = session.conversation_history or []
            recent_assistant = [m.get('content','') for m in history[-5:] if m.get('role') == 'assistant']
            ChatService.logger.debug("validate_and_correct_ai_response called. recent_assistant_count=%d", len(recent_assistant))
            for i, r in enumerate(recent_assistant):
                ChatService.logger.debug("recent_assistant[%d] (len=%d): %s", i, len(r), r[:200])
        except Exception as e:
            ChatService.logger.exception("erro ao ler histórico: %s", e)

        # Regra 1: Nunca repetir perguntas já feitas
        state = session.state
        collected_data = session.get_collected_data()

        if state == "coleta_lead":
            # Se já perguntou nome, não perguntar novamente
            if collected_data.get("asked_name") and "nome" in response.lower():
                corrected_response = corrected_response.replace(
                    "Qual é o seu nome completo?", ""
                ).replace(
                    "nome", ""
                ).strip()

            # Se já tem email/telefone, não pedir novamente
            if (collected_data.get("email") or collected_data.get("phone")) and \
               ("email" in response.lower() or "telefone" in response.lower()):
                # Substituir por próxima pergunta necessária
                if not collected_data.get("name"):
                    corrected_response = "Qual é o seu nome completo?"
                elif not collected_data.get("company"):
                    corrected_response = "Qual empresa você representa?"
                else:
                    corrected_response = "Perfeito! Agora que tenho suas informações, posso criar um orçamento personalizado. Gostaria que eu prepare uma proposta?"

        # Regra 2: Respostas devem ser curtas e diretas
        if len(corrected_response.split()) > 50:
            # Truncar resposta muito longa
            sentences = corrected_response.split('.')
            corrected_response = '.'.join(sentences[:2]) + '.'

        # Regra 3: Sempre terminar com pergunta ou CTA quando apropriado
        has_question = '?' in corrected_response
        has_cta = any(word in corrected_response.lower() for word in [
            'posso', 'gostaria', 'vamos', 'entre em contato', 'preparar'
        ])

        # Não adicionar pergunta genérica se resposta já é específica sobre orçamento/contato
        is_budget_related = any(word in corrected_response.lower() for word in [
            'orçamento', 'orcamento', 'preço', 'preco', 'nome', 'email', 'telefone', 'empresa'
        ])

        if not has_question and not has_cta and not is_budget_related and state not in ['fechamento', 'pos_venda']:
            corrected_response += " Como posso ajudá-lo?"

        # Regra 4: Corrigir informações incorretas sobre a empresa
        corrected_response = corrected_response.replace("Innexar", "nossa empresa")
        if "innexar" in corrected_response.lower() and "representa" not in corrected_response.lower():
            corrected_response = corrected_response.replace("innexar", "sua empresa")

        # Regra 6: Forçar tom profissional
        try:
            # Remover emojis e pictogramas comuns
            emoji_pattern = re.compile("[" 
                u"\U0001F600-\U0001F64F"  # emoticons
                u"\U0001F300-\U0001F5FF"  # symbols & pictographs
                u"\U0001F680-\U0001F6FF"  # transport & map symbols
                u"\U0001F1E0-\U0001F1FF"  # flags
                "]+", flags=re.UNICODE)
            corrected_response = emoji_pattern.sub('', corrected_response)

            # Substituir saudações excessivamente casuais por formais
            corrected_response = corrected_response.replace('Olá! Sou Helena,', 'Olá, sou Helena,')
            corrected_response = corrected_response.replace('Olá! Bem-vindo', 'Olá, bem-vindo')

            # Evitar gírias e expressões muito coloquiais
            replacements = {
                'Que bom!': 'Agradeço o contato.',
                'Perfeito!': 'Entendido.',
                "Obrigado por seu interesse": 'Obrigado pelo contato.'
            }
            for k, v in replacements.items():
                corrected_response = corrected_response.replace(k, v)

            # Garantir fechamento profissional e CTA curta
            if not corrected_response.strip().endswith('?') and 'posso' not in corrected_response.lower():
                # Evitar adicionar pergunta quando for claramente informativo
                # Adicionar CTA profissional quando apropriado
                if any(word in corrected_response.lower() for word in ['orçamento', 'proposta', 'contato', 'entre em contato']):
                    corrected_response = corrected_response.strip() + ' Por favor, informe os detalhes solicitados para que possamos prosseguir.'
                else:
                    corrected_response = corrected_response.strip() + ' Como posso ajudá-lo?' 
        except Exception:
            # Não falhar o fluxo por erros de normalização
            pass

        # Regra 5: Garantir que não há repetições no histórico
        history = session.conversation_history or []
        recent_responses = [msg.get("content", "") for msg in history[-3:] if msg.get("role") == "assistant"]

        for recent in recent_responses:
            if _normalize_text(corrected_response) == _normalize_text(recent):
                # Resposta repetida: tentar gerar variação via provedor (se houver DB disponível)
                alternatives = {
                    _normalize_text("Qual é o seu nome completo?"): "Pode me informar seu nome?",
                    _normalize_text("Qual empresa você representa?"): "De qual empresa você faz parte?",
                    _normalize_text("Para prepararmos um orçamento, preciso do seu email ou telefone."): "Para prosseguir, preciso do seu contato. Qual seu email ou telefone?"
                }

                # Se tivermos acesso ao DB, chamar o provedor para tentar variar a resposta
                if db is not None:
                    try:
                        ChatService.logger.info("Resposta repetida detectada, tentando gerar variação via provedor...")
                        prompt = (
                            "Reescreva a resposta abaixo de forma diferente, mais humana e variada, mantendo o mesmo sentido. "
                            "Se for apropriado, faça uma pergunta de follow-up curta no final.\n\n"
                            f"Resposta original:\n{corrected_response}\n\nResposta reescrita:"
                        )

                        # Prefer lower temperature for professional rephrasing (more deterministic)
                        new_resp = await call_ai_api(prompt, max_tokens=200, db=db, temperature=0.2, meta={"session_id": session.session_id})
                        ChatService.logger.debug("Reescrita tentativa 1 (len=%d): %s", len(new_resp) if new_resp else 0, str(new_resp)[:200])
                        if new_resp and _normalize_text(new_resp) and _normalize_text(new_resp) != _normalize_text(corrected_response):
                            corrected_response = new_resp.strip()
                        else:
                            # Segunda tentativa com temperatura maior
                            new_resp2 = await call_ai_api(prompt + "\nPor favor, use palavras diferentes.", max_tokens=220, db=db, temperature=0.3, meta={"session_id": session.session_id})
                            ChatService.logger.debug("Reescrita tentativa 2 (len=%d): %s", len(new_resp2) if new_resp2 else 0, str(new_resp2)[:200])
                            if new_resp2 and _normalize_text(new_resp2) and _normalize_text(new_resp2) != _normalize_text(corrected_response):
                                corrected_response = new_resp2.strip()
                            else:
                                corrected_response = alternatives.get(_normalize_text(corrected_response), corrected_response)
                    except Exception:
                        # Se falhar ao chamar o provedor, usar alternativa simples
                        corrected_response = alternatives.get(_normalize_text(corrected_response), corrected_response)
                else:
                    corrected_response = alternatives.get(_normalize_text(corrected_response), corrected_response)

        return corrected_response.strip()

    @staticmethod
    def extract_data_from_message(message: str, session: ChatSession) -> Dict[str, Any]:
        """Extrai dados automaticamente da mensagem do usuário"""
        extracted = {}

        # Email (com validação básica)
        email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', message)
        if email_match and not session.has_data("email"):
            email = email_match.group(0).strip()
            # Validação básica: deve ter @ e domínio válido
            if '@' in email and '.' in email.split('@')[1]:
                extracted["email"] = email

        # Telefone (com validação mais rigorosa)
        phone_match = re.search(r'(\+?55\s?)?(\(?\d{2}\)?\s?)?(\d{4,5}[-.\s]?\d{4})', message)
        if phone_match and not session.has_data("phone"):
            phone = phone_match.group(0).replace(' ', '').replace('(', '').replace(')', '').replace('-', '').replace('.', '').strip()
            # Deve ter pelo menos 10 dígitos (DDD + número)
            if phone.isdigit() and len(phone) >= 10:
                extracted["phone"] = phone

        # Limpar mensagem removendo email e telefone já extraídos
        clean_message = message
        if "email" in extracted:
            clean_message = clean_message.replace(extracted["email"], "")
        if "phone" in extracted:
            clean_message = clean_message.replace(extracted["phone"], "")

        # Tentativas diretas de extrair nome a partir de padrões comuns em Português
        # Ex.: "Meu nome é João Silva", "Me chamo João", "Sou João Silva"
        if not session.has_data("name"):
            name_patterns = [
                r"(?:meu nome é|me chamo|meu nome|nome é|sou)\s+([A-Za-zÀ-ÿ'\-\s]{2,80})",
                r"^([A-ZÀ-ÿ][a-zà-ÿ]+\s+[A-ZÀ-ÿ][a-zà-ÿ]+)$"
            ]
            for pat in name_patterns:
                m = re.search(pat, message, re.IGNORECASE)
                if m:
                    candidate = m.group(1).strip()
                    # Remover pontuação no final
                    candidate = re.sub(r"[\.,;!\?]+$", "", candidate).strip()
                    # Ignorar se contém @ ou dígitos
                    if '@' not in candidate and not any(ch.isdigit() for ch in candidate):
                        extracted["name"] = candidate
                        # Remover o trecho reconhecido da mensagem limpa para evitar confusão posterior
                        clean_message = clean_message.replace(m.group(0), "")
                        break

        # Algoritmo simplificado e robusto para nome e empresa
        # Tentar extrair nome/empresa se:
        # 1. Conseguiu extrair email OU telefone válido, OU
        # 2. A mensagem parece ser uma resposta direta a pergunta anterior (nome simples)
        has_valid_contact = "email" in extracted or "phone" in extracted

        # Só considerar como resposta de nome se:
        # - Tem 2-4 palavras
        # - Não tem números
        # - Não tem @
        # - Não tem palavras de saudação/orçamento
        greeting_words = ['ola', 'oi', 'bom', 'boa', 'quero', 'gostaria', 'preciso', 'orçamento', 'orcamento', 'sistema', 'desenvolvimento', 'site', 'app']
        has_greeting_words = any(word.lower() in greeting_words for word in clean_message.lower().split())

        seems_like_name_response = (len(clean_message.strip().split()) >= 2 and
                                   len(clean_message.strip().split()) <= 4 and
                                   not any(char.isdigit() for char in clean_message) and
                                   not '@' in clean_message and
                                   not has_greeting_words)

        words = [w.strip() for w in clean_message.split() if w.strip() and len(w.strip()) > 1]

        if words and len(words) >= 2 and len(words) <= 10 and (has_valid_contact or seems_like_name_response):  # Processar se tem contato válido OU parece resposta de nome
            # Remover palavras comuns que não são nome/empresa
            stop_words = ['meu', 'minha', 'eu', 'sou', 'da', 'do', 'de', 'em', 'para', 'com', 'por', 'um', 'uma', 'o', 'a', 'os', 'as', 'e', 'que', 'como', 'mais', 'menos', 'muito', 'pouco']

            filtered_words = [w for w in words if w.lower() not in stop_words]

            if len(filtered_words) >= 2:
                # Indicadores de empresa (mais abrangentes)
                company_indicators = [
                    'ltda', 's.a.', 's/a', 'empresa', 'company', 'ltd', 'inc', 'corp', 'comércio', 'serviços',
                    'consultoria', 'sistemas', 'tecnologia', 'software', 'solucoes', 'soluções', 'informática',
                    'digital', 'tech', 'sistemas', 'desenvolvimento', 'marketing', 'vendas', 'logística',
                    'transporte', 'construção', 'engenharia', 'médica', 'hospital', 'clínica', 'escola', 'faculdade'
                ]

                # Estratégia 1: Procurar empresa por indicadores
                for i in range(len(filtered_words) - 1, 0, -1):
                    possible_company = ' '.join(filtered_words[i:])
                    possible_name = ' '.join(filtered_words[:i])

                    # Verificar se parece empresa
                    has_indicator = any(indicator.lower() in possible_company.lower() for indicator in company_indicators)
                    is_short_company = len(possible_company.split()) <= 3 and possible_company[0].isupper()
                    looks_like_company = has_indicator or is_short_company

                    # Verificar se nome parece válido (2-4 palavras)
                    name_parts = possible_name.split()
                    valid_name = 2 <= len(name_parts) <= 4 and all(len(part) >= 2 for part in name_parts)

                    if looks_like_company and valid_name and len(possible_company) >= 2:
                        if not session.has_data("name"):
                            extracted["name"] = possible_name.strip()
                        if not session.has_data("company"):
                            extracted["company"] = possible_company.strip()
                        return extracted  # Retornar assim que encontrar uma combinação válida

                # Estratégia 2: Fallback para padrões simples se não encontrou empresa
                if not extracted.get("name") and not extracted.get("company"):
                    if len(filtered_words) == 2:
                        # 2 palavras = nome completo
                        if not session.has_data("name"):
                            extracted["name"] = ' '.join(filtered_words).strip()
                    elif len(filtered_words) == 3:
                        # Verificar se a terceira palavra parece empresa
                        third_word = filtered_words[2]
                        # Palavras comuns que podem ser parte do nome
                        common_name_words = ['da', 'de', 'do', 'dos', 'das', 'e', 'silva', 'santos', 'souza', 'oliveira', 'costa', 'pereira', 'rodrigues', 'almeida', 'carvalho', 'fernandes', 'gonçalves', 'martins', 'ribeiro', 'sousa']

                        # Não considerar palavras muito comuns como empresa
                        is_common_word = third_word.lower() in common_name_words
                        has_company_indicator = any(indicator.lower() in third_word.lower() for indicator in company_indicators)
                        looks_like_company = (third_word[0].isupper() and len(third_word) > 3 and
                                            has_company_indicator and not is_common_word)

                        if looks_like_company:
                            # 2 primeiras = nome, última = empresa
                            if not session.has_data("name"):
                                extracted["name"] = ' '.join(filtered_words[:2]).strip()
                            if not session.has_data("company"):
                                extracted["company"] = third_word.strip()
                        else:
                            # Todas 3 = nome (João Silva Santos/Empresa)
                            if not session.has_data("name"):
                                extracted["name"] = ' '.join(filtered_words).strip()
                    elif len(filtered_words) >= 4:
                        # Assumir: primeiras 2-3 = nome, resto = empresa
                        name_end = 2 if len(filtered_words) <= 5 else 3
                        if not session.has_data("name"):
                            extracted["name"] = ' '.join(filtered_words[:name_end]).strip()
                        if not session.has_data("company"):
                            extracted["company"] = ' '.join(filtered_words[name_end:]).strip()

        return extracted

    @staticmethod
    async def process_user_message(message: str, session: ChatSession, db: AsyncSession) -> Dict[str, Any]:
        """Processa mensagem do usuário e atualiza sessão"""
        # Adicionar mensagem ao histórico
        session.add_message("user", message)

        # Persistir também em ai_chat_messages para histórico por usuário/admin
        try:
            # Tentar obter um user_id associado (fallback para admin 1)
            user_id = None
            try:
                # Se session.collected_data contiver um owner_id ou user_id, use
                cd = session.get_collected_data() or {}
                user_id = cd.get("user_id") or cd.get("owner_id")
            except Exception:
                user_id = None

            if user_id is None:
                # Buscar um admin ativo
                from app.models.user import User as UserModel
                try:
                    admin_q = await db.execute(select(UserModel).where(UserModel.role == 'admin', UserModel.is_active == True).limit(1))
                    admin_user = admin_q.scalar_one_or_none()
                    if admin_user:
                        user_id = admin_user.id
                except Exception:
                    user_id = None

            if user_id is None:
                user_id = 1

            ai_msg = AIChatMessage(user_id=user_id, role="user", content=message, message_metadata={})
            db.add(ai_msg)
        except Exception:
            ChatService.logger.exception("Falha ao persistir AIChatMessage para user message")

        # Extrair dados automaticamente
        extracted_data = ChatService.extract_data_from_message(message, session)

        # Atualizar dados coletados
        for key, value in extracted_data.items():
            session.set_collected_data(key, value)

        # Se extraímos dados de contato (email/nome/phone), persistir imediatamente
        # e marcar a sessão como já saudada para evitar re-saudação.
        try:
            if any(k in extracted_data for k in ('email', 'name', 'phone')):
                # Marcar greeted para evitar que a assistente pergunte novamente
                try:
                    session.set_collected_data('greeted', True)
                except Exception:
                    pass

                from sqlalchemy.orm.attributes import flag_modified
                try:
                    flag_modified(session, 'collected_data')
                except Exception:
                    ChatService.logger.debug('flag_modified collected_data não aplicável (persistência imediata)')

                try:
                    await db.commit()
                    await db.refresh(session)
                except Exception:
                    try:
                        await db.rollback()
                    except Exception:
                        pass
        except Exception:
            # Se houver qualquer erro ao persistir os dados de contato, não interromper o fluxo
            try:
                await db.rollback()
            except Exception:
                pass

        # Analisar intenção
        intent = ChatService.analyze_message_intent(message, session)

        # Atualizar flags de intenção
        if intent["has_name"]:
            session.set_collected_data("asked_name", False)  # Já respondeu
        if intent["has_company"]:
            session.set_collected_data("asked_company", False)  # Já respondeu

        # Determinar próximo estado
        next_state = ChatService.determine_next_state(session.state, intent, session)

        # Atualizar estado se necessário
        if next_state != session.state:
            from app.models.chat_session import ChatSessionState
            session.update_state(ChatSessionState(next_state))

        # Salvar mudanças - marcar collected_data e conversation_history como modificados para campos JSON
        from sqlalchemy.orm.attributes import flag_modified
        try:
            flag_modified(session, 'collected_data')  # Força detecção de mudanças no campo JSON
        except Exception:
            ChatService.logger.debug("flag_modified collected_data não aplicável")

        try:
            flag_modified(session, 'conversation_history')
        except Exception:
            ChatService.logger.debug("flag_modified conversation_history não aplicável")
        try:
            await db.commit()
            await db.refresh(session)  # Recarrega para confirmar persistência
        except Exception as e:
            try:
                await db.rollback()
            except Exception:
                pass
            ChatService.logger.exception("Erro ao persistir session changes: %s", e)
            raise

        return {
            "extracted_data": extracted_data,
            "intent": intent,
            "next_state": next_state,
            "session_data": session.get_collected_data()
        }

    @staticmethod
    async def _send_email_via_api(data: Dict[str, Any]) -> Dict[str, Any]:
        """Envia email via API interna do CRM"""
        try:
            import httpx

            crm_api_url = "http://backend:8000"  # URL interna do container
            from app.core.config import settings
            api_token = settings.EXTERNAL_API_TOKEN
            try:
                api_token = await ChatService._get_api_token(db)
            except Exception:
                pass

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{crm_api_url}/api/ai/send-email",
                    headers={"X-API-Token": api_token},
                    json={
                        "to": data.get("to"),
                        "subject": data.get("subject", "Mensagem da Innexar"),
                        "template": data.get("template", "welcome_lead"),
                        "variables": data.get("variables", {}),
                        "priority": data.get("priority", "normal"),
                        "lead_id": data.get("lead_id")
                    },
                    timeout=15.0
                )

                if response.status_code == 200:
                    result = response.json()
                    return {"status": "success", "email_id": result.get("action", "sent")}
                else:
                    return {"status": "error", "detail": f"HTTP {response.status_code}: {response.text}"}

        except Exception as e:
            return {"status": "error", "detail": str(e)}

    @staticmethod
    async def _open_ticket_via_api(data: Dict[str, Any]) -> Dict[str, Any]:
        """Abre ticket de suporte via API interna do CRM"""
        try:
            import httpx

            crm_api_url = "http://backend:8000"  # URL interna do container
            from app.core.config import settings
            api_token = settings.EXTERNAL_API_TOKEN
            try:
                api_token = await ChatService._get_api_token(db)
            except Exception:
                pass

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{crm_api_url}/api/ai/open-ticket",
                    headers={"X-API-Token": api_token},
                    json={
                        "title": data.get("title"),
                        "description": data.get("description"),
                        "priority": data.get("priority", "normal"),
                        "category": data.get("category", "technical_support"),
                        "customer_email": data.get("customer_email"),
                        "customer_name": data.get("customer_name"),
                        "tags": data.get("tags", [])
                    },
                    timeout=15.0
                )

                if response.status_code == 200:
                    result = response.json()
                    return {
                        "status": "success",
                        "ticket_id": result.get("ticket_id"),
                        "ticket_number": result.get("ticket_number")
                    }
                else:
                    return {"status": "error", "detail": f"HTTP {response.status_code}: {response.text}"}

        except Exception as e:
            return {"status": "error", "detail": str(e)}

    @staticmethod
    async def _get_api_token(db: AsyncSession) -> Optional[str]:
        """Tenta obter o token de API usado para endpoints externos a partir do banco.
        Estratégia:
        - Procurar em `ai_configs.api_key` por registro `is_default=True` ou nome contendo 'external'
        - Se não encontrado, retornar None (caller fará fallback para settings)
        """
        try:
            from app.models.ai_config import AIConfig
            from sqlalchemy import select

            # Primeiro, procurar registro marcado como is_default e com api_key
            q = await db.execute(select(AIConfig).where(AIConfig.is_default == True, AIConfig.api_key != None))
            cfg = q.scalar_one_or_none()
            if cfg and getattr(cfg, 'api_key', None):
                return cfg.api_key

            # Em seguida, procurar por nomes que contenham 'external' ou 'external_api'
            q2 = await db.execute(select(AIConfig).where(AIConfig.name.ilike('%external%'), AIConfig.api_key != None))
            cfg2 = q2.scalar_one_or_none()
            if cfg2 and getattr(cfg2, 'api_key', None):
                return cfg2.api_key

            # Por fim, pegar qualquer api_key não vazia como fallback
            q3 = await db.execute(select(AIConfig).where(AIConfig.api_key != None))
            any_cfg = q3.scalar_one_or_none()
            if any_cfg and getattr(any_cfg, 'api_key', None):
                return any_cfg.api_key

        except Exception:
            ChatService.logger.exception("Erro ao buscar api token no DB")

        return None

    @staticmethod
    def validate_action(action: Dict[str, Any]) -> (bool, Optional[str]):
        """Validação simples de schema para ações conhecidas. Retorna (ok, reason).
        Não usa dependência externa; valida apenas campos obrigatórios mínimos.
        """
        try:
            if not isinstance(action, dict):
                return False, "action_not_dict"

            a_type = action.get('type')
            if not a_type or not isinstance(a_type, str):
                return False, "missing_or_invalid_type"

            # Regras mínimas por tipo
            if a_type == 'create_lead':
                # precisa de name e pelo menos email ou phone
                name = action.get('name')
                email = action.get('email')
                phone = action.get('phone')
                if not name:
                    return False, 'create_lead_missing_name'
                if not (email or phone):
                    return False, 'create_lead_missing_contact'
                return True, None

            if a_type == 'create_quote':
                contact_email = action.get('contact_email')
                project_description = action.get('project_description')
                if not (contact_email or action.get('contact_id')):
                    return False, 'create_quote_missing_contact'
                if not project_description:
                    return False, 'create_quote_missing_description'
                return True, None

            if a_type == 'schedule_meeting':
                # require date/time or preferred_slot and attendees
                if not (action.get('datetime') or action.get('preferred_slot')):
                    return False, 'schedule_missing_datetime'
                return True, None

            # Default: accept if has type and at least one other key
            keys = [k for k in action.keys() if k != 'type']
            if keys:
                return True, None
            return False, 'unknown_action_no_fields'
        except Exception as e:
            ChatService.logger.exception('validate_action error: %s', e)
            return False, 'validation_exception'

    @staticmethod
    async def parse_or_regenerate_actions(validated_response: str, session: ChatSession, db: AsyncSession, max_attempts: int = 2):
        """Tenta extrair ações do `validated_response`. Se houver uma tag <ACTION> mas o parser
        não conseguir extrair JSON válido, solicita ao provedor uma resposta STRICT contendo
        apenas as tags <ACTION> com JSON válido (temp 0.0) e tenta parsear novamente.

        Retorna uma tupla (actions_list, regenerated_response_or_None).
        """
        from app.core.ai_prompts import extract_actions_from_response
        from app.api.ai import call_ai_api

        actions = extract_actions_from_response(validated_response)

        # Validate extracted actions and filter invalid ones
        valid_actions = []
        invalid_actions = []
        for a in actions:
            ok, reason = ChatService.validate_action(a)
            if ok:
                valid_actions.append(a)
            else:
                invalid_actions.append((a, reason))

        if valid_actions and not invalid_actions:
            return valid_actions, None

        # se há uma tentativa de ACTION mas o parser não extraiu nada, tentar regenerar
        if "<ACTION" in (validated_response or ""):
            regen_prompt = (
                "The assistant previously attempted to return one or more <ACTION> tags but the JSON inside them was malformed.\n"
                "You must RESPOND ONLY with one or more <ACTION> tags containing VALID JSON (use double quotes) and nothing else.\n"
                "Examples:\n"
                "<ACTION type=\"create_quote\">{\"session_id\":\"abc\", \"project_description\":\"...\"}</ACTION>\n"
                "Do not include any free text, explanation, or extra characters.\n\n"
                "Original assistant output:\n" + (validated_response or "") + "\n\n"
                "Please re-output the ACTION tags only, with valid JSON."
            )
            for attempt in range(max_attempts):
                try:
                    regen_resp = await call_ai_api(regen_prompt, max_tokens=300, db=db, temperature=0.0, meta={"session_id": session.session_id, "regen_attempt": attempt+1})
                except Exception:
                    regen_resp = None

                if not regen_resp:
                    continue

                regen_actions = extract_actions_from_response(regen_resp)
                if regen_actions:
                    # validate regen actions
                    valid_regen = []
                    for ra in regen_actions:
                        ok, reason = ChatService.validate_action(ra)
                        if ok:
                            valid_regen.append(ra)
                        else:
                            ChatService.logger.info("Regenerated action invalid: %s", reason)
                    if valid_regen:
                        return valid_regen, regen_resp

        # If we had some valid actions earlier, return them even if others were invalid
        if valid_actions:
            return valid_actions, None

        return [], None
