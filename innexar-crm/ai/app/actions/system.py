"""
Automated Actions System
Executes actions based on LLM responses and integrates with CRM
"""

import json
import re
from typing import Dict, List, Any, Optional
import httpx
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from app.core.config import settings
from app.core.database import get_crm_db
from app.core.models import ActionLog
from app.actions.email_templates import email_templates

class ActionSystem:
    """Manages automated actions triggered by AI responses"""

    def __init__(self, config=None):
        self.config = config or settings
        self.action_handlers = {
            "create_lead": self._handle_create_lead,
            "create_quote": self._handle_create_quote,
            "send_email": self._handle_send_email,
            "open_ticket": self._handle_open_ticket,
            "schedule_meeting": self._handle_schedule_meeting,
            "update_contact": self._handle_update_contact
        }

    def extract_actions_from_response(self, response: str) -> List[Dict[str, Any]]:
        """
        Extract action commands from LLM response

        Looks for JSON blocks or structured action commands in the response

        Args:
            response: LLM response text

        Returns:
            List of action dictionaries
        """
        actions = []

        # Look for JSON action blocks
        json_pattern = r'```json\s*(\{.*?\})\s*```'
        json_matches = re.findall(json_pattern, response, re.DOTALL)

        for json_str in json_matches:
            try:
                action_data = json.loads(json_str.strip())
                if self._validate_action(action_data):
                    actions.append(action_data)
            except json.JSONDecodeError:
                continue

        # Look for action keywords followed by JSON
        action_keywords = ["ACTION:", "EXECUTE:", "RUN:"]
        for keyword in action_keywords:
            if keyword in response:
                # Extract everything after the keyword
                parts = response.split(keyword, 1)
                if len(parts) > 1:
                    action_part = parts[1].strip()
                    # Try to parse as JSON
                    try:
                        action_data = json.loads(action_part)
                        if self._validate_action(action_data):
                            actions.append(action_data)
                    except json.JSONDecodeError:
                        continue

        return actions

    def _validate_action(self, action_data: Dict[str, Any]) -> bool:
        """Validate action structure"""
        required_fields = ["type"]
        return (
            isinstance(action_data, dict) and
            all(field in action_data for field in required_fields) and
            action_data["type"] in self.action_handlers
        )

    async def execute_actions(
        self,
        actions: List[Dict[str, Any]],
        conversation_id: str
    ) -> List[Dict[str, Any]]:
        """
        Execute multiple actions

        Args:
            actions: List of action dictionaries
            conversation_id: Conversation session ID

        Returns:
            List of execution results
        """
        results = []

        for action in actions:
            try:
                action_type = action.get("type")
                if action_type not in self.action_handlers:
                    results.append({
                        "action": action_type,
                        "success": False,
                        "error": f"Unknown action type: {action_type}"
                    })
                    continue

                # Execute action
                handler = self.action_handlers[action_type]
                result = await handler(action, conversation_id)

                results.append({
                    "action": action_type,
                    "success": result.get("success", False),
                    "result": result
                })

            except Exception as e:
                results.append({
                    "action": action.get("type", "unknown"),
                    "success": False,
                    "error": str(e)
                })

        return results

    async def _handle_create_lead(self, action: Dict[str, Any], conversation_id: str) -> Dict[str, Any]:
        """Handle create_lead action"""
        try:
            # Extract lead data
            lead_data = {
                "name": action.get("name", "").strip(),
                "email": action.get("email", "").strip().lower(),
                "phone": action.get("phone", "").strip() if action.get("phone") else None,
                "company": action.get("company", "").strip() if action.get("company") else None,
                "source": action.get("source", "ai_chat"),
                "notes": action.get("message", action.get("notes", "")),
                "status": "new"
            }

            # Validate required fields
            if not lead_data["name"] or not lead_data["email"]:
                return {"success": False, "error": "Nome e email são obrigatórios"}

            # Check if lead already exists
            async with get_crm_db() as db:
                from app.core.models import Contact  # Import here to avoid circular imports

                existing = await db.execute(
                    f"SELECT id FROM crm_core.contacts WHERE email = '{lead_data['email']}'"
                )
                existing_lead = existing.fetchone()

                if existing_lead:
                    return {
                        "success": True,
                        "action": "lead_exists",
                        "contact_id": existing_lead[0],
                        "message": "Lead já existe no sistema"
                    }

                # Create new lead
                result = await db.execute("""
                    INSERT INTO crm_core.contacts
                    (name, email, phone, company, source, notes, status, created_at, updated_at)
                    VALUES ($1, $2, $3, $4, $5, $6, $7, NOW(), NOW())
                    RETURNING id
                """, [
                    lead_data["name"],
                    lead_data["email"],
                    lead_data["phone"],
                    lead_data["company"],
                    lead_data["source"],
                    lead_data["notes"],
                    lead_data["status"]
                ])

                contact_id = result.fetchone()[0]

                # Log action
                await self._log_action("create_lead", action, conversation_id, contact_id, "contact")

                return {
                    "success": True,
                    "action": "lead_created",
                    "contact_id": contact_id,
                    "message": f"Lead '{lead_data['name']}' criado com sucesso"
                }

        except Exception as e:
            return {"success": False, "error": str(e)}

    async def _send_email_via_smtp(self, email_data: Dict[str, Any]) -> bool:
        """Send email via SMTP"""
        try:
            # SMTP configuration
            smtp_server = self.config.smtp_server or "smtp.gmail.com"
            smtp_port = self.config.smtp_port or 587
            smtp_user = self.config.smtp_user
            smtp_pass = self.config.smtp_pass
            smtp_from = self.config.smtp_from or smtp_user

            if not smtp_user or not smtp_pass:
                print("⚠️ SMTP not configured - email not sent")
                return False

            # Create message
            msg = MIMEMultipart('alternative')
            msg['From'] = f"Innexar <{smtp_from}>"
            msg['To'] = email_data["to"]
            msg['Subject'] = email_data["subject"]

            # Add priority
            priority = email_data.get("priority", "normal")
            if priority == "high":
                msg['X-Priority'] = '1'
                msg['X-MSMail-Priority'] = 'High'
            elif priority == "low":
                msg['X-Priority'] = '5'
                msg['X-MSMail-Priority'] = 'Low'

            # Add content
            msg.attach(MIMEText(email_data["text_content"], 'plain'))
            msg.attach(MIMEText(email_data["html_content"], 'html'))

            # Send email
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)
            server.quit()

            return True

        except Exception as e:
            print(f"❌ Email send failed: {e}")
            return False

    async def _handle_create_quote(self, action: Dict[str, Any], conversation_id: str) -> Dict[str, Any]:
        """Handle create_quote action"""
        try:
            contact_email = action.get("contact_email")
            if not contact_email:
                return {"success": False, "error": "Email do contato é obrigatório"}

            async with get_crm_db() as db:
                # Find contact
                contact_result = await db.execute(
                    f"SELECT id, name FROM crm_core.contacts WHERE email = '{contact_email}'"
                )
                contact = contact_result.fetchone()

                if not contact:
                    return {"success": False, "error": "Contato não encontrado"}

                contact_id, contact_name = contact

                # Create opportunity
                opportunity_data = {
                    "contact_id": contact_id,
                    "title": action.get("title", f"Orçamento - {contact_name}"),
                    "description": action.get("project_description", action.get("description", "")),
                    "value": action.get("budget", action.get("value")),
                    "stage": action.get("stage", "qualification"),
                    "probability": action.get("probability", 25),
                    "expected_close_date": action.get("timeline", action.get("expected_close_date")),
                    "source": "ai_chat"
                }

                result = await db.execute("""
                    INSERT INTO crm_core.opportunities
                    (contact_id, title, description, value, stage, probability, expected_close_date, source, created_at, updated_at)
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8, NOW(), NOW())
                    RETURNING id
                """, [
                    opportunity_data["contact_id"],
                    opportunity_data["title"],
                    opportunity_data["description"],
                    opportunity_data["value"],
                    opportunity_data["stage"],
                    opportunity_data["probability"],
                    opportunity_data["expected_close_date"],
                    opportunity_data["source"]
                ])

                opportunity_id = result.fetchone()[0]

                # Log action
                await self._log_action("create_quote", action, conversation_id, opportunity_id, "opportunity")

                return {
                    "success": True,
                    "action": "quote_created",
                    "opportunity_id": opportunity_id,
                    "contact_id": contact_id,
                    "message": f"Orçamento criado para {contact_name}"
                }

        except Exception as e:
            return {"success": False, "error": str(e)}

    async def _send_email_via_smtp(self, email_data: Dict[str, Any]) -> bool:
        """Send email via SMTP"""
        try:
            # SMTP configuration
            smtp_server = self.config.smtp_server or "smtp.gmail.com"
            smtp_port = self.config.smtp_port or 587
            smtp_user = self.config.smtp_user
            smtp_pass = self.config.smtp_pass
            smtp_from = self.config.smtp_from or smtp_user

            if not smtp_user or not smtp_pass:
                print("⚠️ SMTP not configured - email not sent")
                return False

            # Create message
            msg = MIMEMultipart('alternative')
            msg['From'] = f"Innexar <{smtp_from}>"
            msg['To'] = email_data["to"]
            msg['Subject'] = email_data["subject"]

            # Add priority
            priority = email_data.get("priority", "normal")
            if priority == "high":
                msg['X-Priority'] = '1'
                msg['X-MSMail-Priority'] = 'High'
            elif priority == "low":
                msg['X-Priority'] = '5'
                msg['X-MSMail-Priority'] = 'Low'

            # Add content
            msg.attach(MIMEText(email_data["text_content"], 'plain'))
            msg.attach(MIMEText(email_data["html_content"], 'html'))

            # Send email
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)
            server.quit()

            return True

        except Exception as e:
            print(f"❌ Email send failed: {e}")
            return False

    async def _handle_send_email(self, action: Dict[str, Any], conversation_id: str) -> Dict[str, Any]:
        """Handle send_email action"""
        try:
            # Get template content
            template_name = action.get("template", "welcome_lead")
            variables = action.get("variables", {})

            template_data = email_templates.get_template(template_name, variables)

            # Override subject if provided
            subject = action.get("subject") or template_data["subject"]
            recipient = action.get("to")

            if not recipient:
                return {"success": False, "error": "Destinatário é obrigatório"}

            # Prepare email data
            email_data = {
                "to": recipient,
                "subject": subject,
                "template": template_name,
                "variables": variables,
                "priority": action.get("priority", "normal"),
                "html_content": template_data["html"],
                "text_content": template_data["text"]
            }

            # Send email via SMTP (direct implementation)
            success = await self._send_email_via_smtp(email_data)

            if success:
                # Log action
                await self._log_action("send_email", action, conversation_id, None, None)

                return {
                    "success": True,
                    "action": "email_sent",
                    "recipient": recipient,
                    "template": template_name,
                    "subject": subject,
                    "message": "Email enviado com sucesso"
                }
            else:
                return {"success": False, "error": "Falha no envio do email"}

        except Exception as e:
            return {"success": False, "error": str(e)}

    async def _send_email_via_smtp(self, email_data: Dict[str, Any]) -> bool:
        """Send email via SMTP"""
        try:
            # SMTP configuration
            smtp_server = self.config.smtp_server or "smtp.gmail.com"
            smtp_port = self.config.smtp_port or 587
            smtp_user = self.config.smtp_user
            smtp_pass = self.config.smtp_pass
            smtp_from = self.config.smtp_from or smtp_user

            if not smtp_user or not smtp_pass:
                print("⚠️ SMTP not configured - email not sent")
                return False

            # Create message
            msg = MIMEMultipart('alternative')
            msg['From'] = f"Innexar <{smtp_from}>"
            msg['To'] = email_data["to"]
            msg['Subject'] = email_data["subject"]

            # Add priority
            priority = email_data.get("priority", "normal")
            if priority == "high":
                msg['X-Priority'] = '1'
                msg['X-MSMail-Priority'] = 'High'
            elif priority == "low":
                msg['X-Priority'] = '5'
                msg['X-MSMail-Priority'] = 'Low'

            # Add content
            msg.attach(MIMEText(email_data["text_content"], 'plain'))
            msg.attach(MIMEText(email_data["html_content"], 'html'))

            # Send email
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)
            server.quit()

            return True

        except Exception as e:
            print(f"❌ Email send failed: {e}")
            return False

    async def _handle_open_ticket(self, action: Dict[str, Any], conversation_id: str) -> Dict[str, Any]:
        """Handle open_ticket action"""
        try:
            ticket_data = {
                "title": action.get("title"),
                "description": action.get("description"),
                "priority": action.get("priority", "normal"),
                "category": action.get("category", "technical_support"),
                "customer_email": action.get("customer_email"),
                "customer_name": action.get("customer_name"),
                "tags": action.get("tags", [])
            }

            if not all([ticket_data["title"], ticket_data["description"], ticket_data["customer_email"]]):
                return {"success": False, "error": "Título, descrição e email são obrigatórios"}

            # Call CRM API to open ticket
            async with httpx.AsyncClient() as client:
                crm_url = f"{self.config.crm_api_url}/api/ai/open-ticket"
                response = await client.post(
                    crm_url,
                    headers={"X-API-Token": self.config.crm_api_token or ""},
                    json=ticket_data,
                    timeout=15.0
                )

                if response.status_code == 200:
                    result = response.json()
                    return {
                        "success": True,
                        "action": "ticket_opened",
                        "ticket_id": result.get("ticket_id"),
                        "ticket_number": result.get("ticket_number"),
                        "message": f"Ticket criado com sucesso"
                    }
                else:
                    return {
                        "success": False,
                        "error": f"Falha ao criar ticket: HTTP {response.status_code}"
                    }

        except Exception as e:
            return {"success": False, "error": str(e)}

    async def _send_email_via_smtp(self, email_data: Dict[str, Any]) -> bool:
        """Send email via SMTP"""
        try:
            # SMTP configuration
            smtp_server = self.config.smtp_server or "smtp.gmail.com"
            smtp_port = self.config.smtp_port or 587
            smtp_user = self.config.smtp_user
            smtp_pass = self.config.smtp_pass
            smtp_from = self.config.smtp_from or smtp_user

            if not smtp_user or not smtp_pass:
                print("⚠️ SMTP not configured - email not sent")
                return False

            # Create message
            msg = MIMEMultipart('alternative')
            msg['From'] = f"Innexar <{smtp_from}>"
            msg['To'] = email_data["to"]
            msg['Subject'] = email_data["subject"]

            # Add priority
            priority = email_data.get("priority", "normal")
            if priority == "high":
                msg['X-Priority'] = '1'
                msg['X-MSMail-Priority'] = 'High'
            elif priority == "low":
                msg['X-Priority'] = '5'
                msg['X-MSMail-Priority'] = 'Low'

            # Add content
            msg.attach(MIMEText(email_data["text_content"], 'plain'))
            msg.attach(MIMEText(email_data["html_content"], 'html'))

            # Send email
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)
            server.quit()

            return True

        except Exception as e:
            print(f"❌ Email send failed: {e}")
            return False

    async def _handle_schedule_meeting(self, action: Dict[str, Any], conversation_id: str) -> Dict[str, Any]:
        """Handle schedule_meeting action"""
        try:
            meeting_data = {
                "contact_id": action.get("contact_id"),
                "topic": action.get("topic", "Apresentação comercial"),
                "preferred_date": action.get("preferred_date"),
                "notes": action.get("notes")
            }

            # Call CRM API to schedule meeting
            async with httpx.AsyncClient() as client:
                crm_url = f"{self.config.crm_api_url}/api/ai/schedule-meeting"
                response = await client.post(
                    crm_url,
                    headers={"X-API-Token": self.config.crm_api_token or ""},
                    json=meeting_data,
                    timeout=15.0
                )

                if response.status_code == 200:
                    result = response.json()
                    return {
                        "success": True,
                        "action": "meeting_scheduled",
                        "activity_id": result.get("activity_id"),
                        "message": "Reunião agendada com sucesso"
                    }
                else:
                    return {
                        "success": False,
                        "error": f"Falha ao agendar reunião: HTTP {response.status_code}"
                    }

        except Exception as e:
            return {"success": False, "error": str(e)}

    async def _send_email_via_smtp(self, email_data: Dict[str, Any]) -> bool:
        """Send email via SMTP"""
        try:
            # SMTP configuration
            smtp_server = self.config.smtp_server or "smtp.gmail.com"
            smtp_port = self.config.smtp_port or 587
            smtp_user = self.config.smtp_user
            smtp_pass = self.config.smtp_pass
            smtp_from = self.config.smtp_from or smtp_user

            if not smtp_user or not smtp_pass:
                print("⚠️ SMTP not configured - email not sent")
                return False

            # Create message
            msg = MIMEMultipart('alternative')
            msg['From'] = f"Innexar <{smtp_from}>"
            msg['To'] = email_data["to"]
            msg['Subject'] = email_data["subject"]

            # Add priority
            priority = email_data.get("priority", "normal")
            if priority == "high":
                msg['X-Priority'] = '1'
                msg['X-MSMail-Priority'] = 'High'
            elif priority == "low":
                msg['X-Priority'] = '5'
                msg['X-MSMail-Priority'] = 'Low'

            # Add content
            msg.attach(MIMEText(email_data["text_content"], 'plain'))
            msg.attach(MIMEText(email_data["html_content"], 'html'))

            # Send email
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)
            server.quit()

            return True

        except Exception as e:
            print(f"❌ Email send failed: {e}")
            return False

    async def _handle_update_contact(self, action: Dict[str, Any], conversation_id: str) -> Dict[str, Any]:
        """Handle update_contact action"""
        try:
            contact_id = action.get("contact_id")
            updates = action.get("updates", {})

            if not contact_id:
                return {"success": False, "error": "ID do contato é obrigatório"}

            async with get_crm_db() as db:
                # Build update query
                set_parts = []
                values = []
                param_count = 1

                for field, value in updates.items():
                    if field in ["name", "email", "phone", "company", "status", "notes"]:
                        set_parts.append(f"{field} = ${param_count}")
                        values.append(value)
                        param_count += 1

                if not set_parts:
                    return {"success": False, "error": "Nenhum campo para atualizar"}

                values.append(contact_id)  # WHERE clause

                query = f"""
                    UPDATE crm_core.contacts
                    SET {', '.join(set_parts)}, updated_at = NOW()
                    WHERE id = ${param_count}
                    RETURNING id, name
                """

                result = await db.execute(query, values)
                updated = result.fetchone()

                if updated:
                    return {
                        "success": True,
                        "action": "contact_updated",
                        "contact_id": updated[0],
                        "contact_name": updated[1],
                        "message": f"Contato {updated[1]} atualizado"
                    }
                else:
                    return {"success": False, "error": "Contato não encontrado"}

        except Exception as e:
            return {"success": False, "error": str(e)}

    async def _send_email_via_smtp(self, email_data: Dict[str, Any]) -> bool:
        """Send email via SMTP"""
        try:
            # SMTP configuration
            smtp_server = self.config.smtp_server or "smtp.gmail.com"
            smtp_port = self.config.smtp_port or 587
            smtp_user = self.config.smtp_user
            smtp_pass = self.config.smtp_pass
            smtp_from = self.config.smtp_from or smtp_user

            if not smtp_user or not smtp_pass:
                print("⚠️ SMTP not configured - email not sent")
                return False

            # Create message
            msg = MIMEMultipart('alternative')
            msg['From'] = f"Innexar <{smtp_from}>"
            msg['To'] = email_data["to"]
            msg['Subject'] = email_data["subject"]

            # Add priority
            priority = email_data.get("priority", "normal")
            if priority == "high":
                msg['X-Priority'] = '1'
                msg['X-MSMail-Priority'] = 'High'
            elif priority == "low":
                msg['X-Priority'] = '5'
                msg['X-MSMail-Priority'] = 'Low'

            # Add content
            msg.attach(MIMEText(email_data["text_content"], 'plain'))
            msg.attach(MIMEText(email_data["html_content"], 'html'))

            # Send email
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)
            server.quit()

            return True

        except Exception as e:
            print(f"❌ Email send failed: {e}")
            return False

    async def _log_action(
        self,
        action_type: str,
        action_params: Dict[str, Any],
        conversation_id: str,
        entity_id: Optional[int] = None,
        entity_type: Optional[str] = None
    ):
        """Log action execution"""
        try:
            async with get_db() as db:
                log_entry = ActionLog(
                    conversation_id=int(conversation_id) if conversation_id.isdigit() else None,
                    action_type=action_type,
                    action_params=action_params,
                    crm_entity_id=entity_id,
                    crm_entity_type=entity_type,
                    success=True,
                    created_at=datetime.utcnow()
                )
                db.add(log_entry)
                await db.commit()
        except Exception as e:
            print(f"Failed to log action {action_type}: {e}")

    def get_available_actions(self) -> List[Dict[str, Any]]:
        """Get list of available actions with descriptions"""
        return [
            {
                "type": "create_lead",
                "name": "Criar Lead",
                "description": "Cria um novo contato/lead no CRM",
                "parameters": {
                    "name": "string (required)",
                    "email": "string (required)",
                    "phone": "string (optional)",
                    "company": "string (optional)",
                    "message": "string (optional)"
                }
            },
            {
                "type": "create_quote",
                "name": "Criar Orçamento",
                "description": "Cria uma oportunidade/orçamento",
                "parameters": {
                    "contact_email": "string (required)",
                    "project_description": "string (required)",
                    "budget_range": "string (optional)",
                    "timeline": "string (optional)"
                }
            },
            {
                "type": "send_email",
                "name": "Enviar Email",
                "description": "Envia email automático usando templates",
                "parameters": {
                    "to": "string (required)",
                    "subject": "string (required)",
                    "template": "string (optional)",
                    "variables": "object (optional)"
                }
            },
            {
                "type": "open_ticket",
                "name": "Abrir Ticket",
                "description": "Cria um ticket de suporte",
                "parameters": {
                    "title": "string (required)",
                    "description": "string (required)",
                    "customer_email": "string (required)",
                    "priority": "string (optional)",
                    "category": "string (optional)"
                }
            },
            {
                "type": "schedule_meeting",
                "name": "Agendar Reunião",
                "description": "Agenda uma reunião com o contato",
                "parameters": {
                    "contact_id": "integer (required)",
                    "topic": "string (optional)",
                    "preferred_date": "string (optional)"
                }
            },
            {
                "type": "update_contact",
                "name": "Atualizar Contato",
                "description": "Atualiza informações de um contato existente",
                "parameters": {
                    "contact_id": "integer (required)",
                    "updates": "object (required)"
                }
            }
        ]
