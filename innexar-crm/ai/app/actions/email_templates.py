"""
Templates de email profissionais para o sistema de IA Innexar
Templates HTML responsivos e personalizáveis
"""

from typing import Dict, Any

class EmailTemplates:
    """Gerenciador de templates de email"""

    @staticmethod
    def get_template(template_name: str, variables: Dict[str, Any]) -> Dict[str, str]:
        """
        Retorna template de email por nome

        Args:
            template_name: Nome do template
            variables: Variáveis para personalização

        Returns:
            Dict com 'subject', 'html', 'text'
        """
        templates = {
            "welcome_lead": EmailTemplates._welcome_lead_template,
            "proposal_request": EmailTemplates._proposal_request_template,
            "follow_up": EmailTemplates._follow_up_template,
            "support_response": EmailTemplates._support_response_template,
            "meeting_scheduled": EmailTemplates._meeting_scheduled_template,
            "quote_ready": EmailTemplates._quote_ready_template
        }

        template_func = templates.get(template_name, EmailTemplates._default_template)
        return template_func(variables)

    @staticmethod
    def _welcome_lead_template(vars: Dict[str, Any]) -> Dict[str, str]:
        """Template para boas-vindas a novos leads"""
        name = vars.get('name', 'Cliente')
        company = vars.get('company', '')

        subject = f"🚀 Bem-vindo à Innexar{f' - {company}' if company else ''}!"

        html = f"""
        <!DOCTYPE html>
        <html lang="pt-BR">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Bem-vindo à Innexar</title>
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    line-height: 1.6;
                    color: #333;
                    max-width: 600px;
                    margin: 0 auto;
                    background-color: #f8f9fa;
                }}
                .container {{
                    background: white;
                    margin: 20px;
                    border-radius: 10px;
                    overflow: hidden;
                    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
                }}
                .header {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 40px 30px;
                    text-align: center;
                }}
                .content {{
                    padding: 40px 30px;
                }}
                .services {{
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                    gap: 20px;
                    margin: 30px 0;
                }}
                .service-card {{
                    background: #f8f9fa;
                    padding: 20px;
                    border-radius: 8px;
                    text-align: center;
                    border-left: 4px solid #667eea;
                }}
                .button {{
                    display: inline-block;
                    padding: 14px 28px;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    text-decoration: none;
                    border-radius: 6px;
                    font-weight: bold;
                    margin: 20px 0;
                    transition: transform 0.2s;
                }}
                .button:hover {{
                    transform: translateY(-2px);
                }}
                .footer {{
                    background: #2d3748;
                    color: #a0aec0;
                    padding: 30px;
                    text-align: center;
                    font-size: 14px;
                }}
                .contact-info {{
                    background: #f7fafc;
                    padding: 20px;
                    border-radius: 6px;
                    margin: 20px 0;
                }}
                @media (max-width: 600px) {{
                    .services {{
                        grid-template-columns: 1fr;
                    }}
                    .header, .content, .footer {{
                        padding: 20px;
                    }}
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🚀 Bem-vindo à Innexar!</h1>
                    <p>Excelência em Desenvolvimento de Software</p>
                </div>

                <div class="content">
                    <h2>Olá {name}!</h2>

                    <p>Obrigado pelo seu interesse em nossos serviços. Somos <strong>especialistas em desenvolvimento de software</strong> e estamos aqui para ajudar sua empresa a crescer através da tecnologia.</p>

                    <h3>🛠️ Nossos Serviços</h3>
                    <div class="services">
                        <div class="service-card">
                            <h4>🌐 Desenvolvimento Web</h4>
                            <p>Sistemas web modernos com React, Next.js e Python</p>
                        </div>
                        <div class="service-card">
                            <h4>📱 Apps Mobile</h4>
                            <p>Aplicativos nativos e híbridos para iOS e Android</p>
                        </div>
                        <div class="service-card">
                            <h4>☁️ Soluções SaaS</h4>
                            <p>Plataformas escaláveis na nuvem</p>
                        </div>
                        <div class="service-card">
                            <h4>🤝 Consultoria</h4>
                            <p>Orientação técnica especializada</p>
                        </div>
                    </div>

                    <p><strong>Em breve, nossa equipe entrará em contato</strong> para entender melhor suas necessidades e apresentar uma solução personalizada.</p>

                    <div style="text-align: center;">
                        <a href="https://innexar.app/contato" class="button">
                            📅 Agendar Reunião
                        </a>
                    </div>

                    <div class="contact-info">
                        <h4>📞 Entre em Contato</h4>
                        <p><strong>Email:</strong> contato@innexar.app</p>
                        <p><strong>WhatsApp:</strong> +55 11 99999-9999</p>
                        <p><strong>Site:</strong> <a href="https://innexar.app" style="color: #667eea;">innexar.app</a></p>
                    </div>
                </div>

                <div class="footer">
                    <p><strong>Innexar</strong> - Transformando ideias em soluções digitais</p>
                    <p>© 2024 Innexar. Todos os direitos reservados.</p>
                </div>
            </div>
        </body>
        </html>
        """

        text = f"""
Olá {name}!

Bem-vindo à Innexar!

Obrigado pelo seu interesse em nossos serviços. Somos especialistas em desenvolvimento de software e estamos aqui para ajudar sua empresa a crescer através da tecnologia.

NOSSOS SERVIÇOS:
• Desenvolvimento Web - Sistemas modernos com React, Next.js e Python
• Apps Mobile - Aplicativos para iOS e Android
• Soluções SaaS - Plataformas escaláveis na nuvem
• Consultoria - Orientação técnica especializada

Em breve, nossa equipe entrará em contato para entender melhor suas necessidades.

Para agendar uma reunião: https://innexar.app/contato

Atenciosamente,
Equipe Innexar
contato@innexar.app
+55 11 99999-9999
www.innexar.app

---
Este email foi enviado automaticamente pelo sistema de IA da Innexar.
        """

        return {
            "subject": subject,
            "html": html.strip(),
            "text": text.strip()
        }

    @staticmethod
    def _proposal_request_template(vars: Dict[str, Any]) -> Dict[str, str]:
        """Template para solicitação de proposta"""
        name = vars.get('name', 'Cliente')
        project_desc = vars.get('project_description', 'projeto personalizado')

        subject = f"📋 Proposta Personalizada - Innexar"

        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; }}
                .content {{ padding: 30px; max-width: 600px; margin: 0 auto; }}
                .button {{ display: inline-block; padding: 12px 24px; background: #667eea; color: white; text-decoration: none; border-radius: 5px; margin: 20px 0; }}
            </style>
        </head>
        <body>
            <div style="max-width: 600px; margin: 0 auto; background: white; border-radius: 10px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                <div class="header">
                    <h1>📋 Sua Proposta Personalizada</h1>
                    <p>Innexar - Desenvolvimento de Software</p>
                </div>
                <div class="content">
                    <h2>Olá {name}!</h2>
                    <p>Recebemos sua solicitação e estamos preparando uma <strong>proposta personalizada</strong> para seu {project_desc}.</p>
                    <p>Nossa equipe de especialistas analisou suas necessidades e está elaborando uma solução completa, incluindo:</p>
                    <ul>
                        <li>✅ Análise técnica detalhada</li>
                        <li>✅ Cronograma de desenvolvimento</li>
                        <li>✅ Orçamento competitivo</li>
                        <li>✅ Suporte pós-implementação</li>
                    </ul>
                    <p><strong>Em até 24 horas</strong>, você receberá nossa proposta completa por email.</p>
                    <a href="https://innexar.app/contato" class="button">Falar com Especialista</a>
                </div>
            </div>
        </body>
        </html>
        """

        text = f"""
Olá {name}!

Sua Proposta Personalizada - Innexar

Recebemos sua solicitação e estamos preparando uma proposta personalizada para seu {project_desc}.

Nossa equipe analisou suas necessidades e está elaborando uma solução completa.

Em até 24 horas, você receberá nossa proposta completa por email.

Para falar com um especialista: https://innexar.app/contato

Atenciosamente,
Equipe Innexar
        """

        return {
            "subject": subject,
            "html": html.strip(),
            "text": text.strip()
        }

    @staticmethod
    def _follow_up_template(vars: Dict[str, Any]) -> Dict[str, str]:
        """Template para follow-up"""
        name = vars.get('name', 'Cliente')

        subject = f"📞 Acompanhamento - Innexar"

        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; }}
                .content {{ padding: 30px; max-width: 600px; margin: 0 auto; }}
                .button {{ display: inline-block; padding: 12px 24px; background: #667eea; color: white; text-decoration: none; border-radius: 5px; margin: 20px 0; }}
            </style>
        </head>
        <body>
            <div style="max-width: 600px; margin: 0 auto; background: white; border-radius: 10px; overflow: hidden;">
                <div class="header">
                    <h1>📞 Como podemos ajudar?</h1>
                </div>
                <div class="content">
                    <h2>Olá {name}!</h2>
                    <p>Esperamos que esteja tudo bem!</p>
                    <p>Vimos que você demonstrou interesse em nossos serviços recentemente. Gostaríamos de saber se podemos ajudar com seu projeto ou se tem alguma dúvida sobre nossas soluções.</p>
                    <p>Estamos à disposição para:</p>
                    <ul>
                        <li>✅ Tirar dúvidas técnicas</li>
                        <li>✅ Apresentar nosso portfólio</li>
                        <li>✅ Elaborar uma proposta</li>
                        <li>✅ Agendar uma demonstração</li>
                    </ul>
                    <a href="https://innexar.app/contato" class="button">Vamos Conversar!</a>
                </div>
            </div>
        </body>
        </html>
        """

        text = f"""
Olá {name}!

Como podemos ajudar? - Innexar

Esperamos que esteja tudo bem!

Vimos que você demonstrou interesse em nossos serviços recentemente.

Estamos à disposição para tirar dúvidas técnicas, apresentar nosso portfólio, elaborar uma proposta ou agendar uma demonstração.

Vamos conversar: https://innexar.app/contato

Atenciosamente,
Equipe Innexar
        """

        return {
            "subject": subject,
            "html": html.strip(),
            "text": text.strip()
        }

    @staticmethod
    def _support_response_template(vars: Dict[str, Any]) -> Dict[str, str]:
        """Template para resposta de suporte"""
        name = vars.get('name', 'Cliente')
        ticket_number = vars.get('ticket_number', 'N/A')

        subject = f"🎫 Resposta do Suporte - Ticket #{ticket_number}"

        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .header {{ background: linear-gradient(135deg, #28a745 0%, #20c997 100%); color: white; padding: 30px; text-align: center; }}
                .content {{ padding: 30px; max-width: 600px; margin: 0 auto; }}
            </style>
        </head>
        <body>
            <div style="max-width: 600px; margin: 0 auto; background: white; border-radius: 10px; overflow: hidden;">
                <div class="header">
                    <h1>🎫 Suporte Innexar</h1>
                    <p>Ticket #{ticket_number}</p>
                </div>
                <div class="content">
                    <h2>Olá {name}!</h2>
                    <p>Recebemos seu chamado e nossa equipe de suporte técnico já está trabalhando na solução.</p>
                    <p><strong>Status atual:</strong> Em análise</p>
                    <p><strong>Prazo estimado:</strong> 24 horas úteis</p>
                    <p>Acompanhe o andamento do seu ticket através do nosso portal de suporte.</p>
                </div>
            </div>
        </body>
        </html>
        """

        text = f"""
Olá {name}!

Suporte Innexar - Ticket #{ticket_number}

Recebemos seu chamado e nossa equipe de suporte técnico já está trabalhando na solução.

Status atual: Em análise
Prazo estimado: 24 horas úteis

Acompanhe o andamento através do nosso portal de suporte.

Atenciosamente,
Equipe de Suporte Innexar
        """

        return {
            "subject": subject,
            "html": html.strip(),
            "text": text.strip()
        }

    @staticmethod
    def _meeting_scheduled_template(vars: Dict[str, Any]) -> Dict[str, str]:
        """Template para reunião agendada"""
        name = vars.get('name', 'Cliente')
        meeting_date = vars.get('meeting_date', 'a definir')
        meeting_topic = vars.get('meeting_topic', 'apresentação comercial')

        subject = f"📅 Reunião Agendada - Innexar"

        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .header {{ background: linear-gradient(135deg, #6f42c1 0%, #e83e8c 100%); color: white; padding: 30px; text-align: center; }}
                .content {{ padding: 30px; max-width: 600px; margin: 0 auto; }}
                .meeting-info {{ background: #f8f9fa; padding: 20px; border-radius: 8px; margin: 20px 0; }}
            </style>
        </head>
        <body>
            <div style="max-width: 600px; margin: 0 auto; background: white; border-radius: 10px; overflow: hidden;">
                <div class="header">
                    <h1>📅 Reunião Agendada!</h1>
                </div>
                <div class="content">
                    <h2>Olá {name}!</h2>
                    <p>Confirmamos o agendamento da sua reunião conosco!</p>

                    <div class="meeting-info">
                        <h3>📋 Detalhes da Reunião</h3>
                        <p><strong>Data/Hora:</strong> {meeting_date}</p>
                        <p><strong>Tópico:</strong> {meeting_topic}</p>
                        <p><strong>Plataforma:</strong> Google Meet / Zoom</p>
                        <p><strong>Duração:</strong> 30-60 minutos</p>
                    </div>

                    <p>Enviamos o link de acesso alguns minutos antes do horário marcado.</p>
                    <p>Estamos ansiosos para conversar sobre seu projeto!</p>
                </div>
            </div>
        </body>
        </html>
        """

        text = f"""
Olá {name}!

Reunião Agendada - Innexar

Confirmamos o agendamento da sua reunião conosco!

DETALHES DA REUNIÃO:
Data/Hora: {meeting_date}
Tópico: {meeting_topic}
Plataforma: Google Meet / Zoom
Duração: 30-60 minutos

Enviamos o link de acesso alguns minutos antes do horário marcado.

Estamos ansiosos para conversar sobre seu projeto!

Atenciosamente,
Equipe Innexar
        """

        return {
            "subject": subject,
            "html": html.strip(),
            "text": text.strip()
        }

    @staticmethod
    def _quote_ready_template(vars: Dict[str, Any]) -> Dict[str, str]:
        """Template para orçamento pronto"""
        name = vars.get('name', 'Cliente')
        project_name = vars.get('project_name', 'projeto')

        subject = f"📄 Orçamento Pronto - {project_name}"

        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .header {{ background: linear-gradient(135deg, #fd7e14 0%, #ffc107 100%); color: white; padding: 30px; text-align: center; }}
                .content {{ padding: 30px; max-width: 600px; margin: 0 auto; }}
                .button {{ display: inline-block; padding: 12px 24px; background: #fd7e14; color: white; text-decoration: none; border-radius: 5px; margin: 20px 0; }}
            </style>
        </head>
        <body>
            <div style="max-width: 600px; margin: 0 auto; background: white; border-radius: 10px; overflow: hidden;">
                <div class="header">
                    <h1>📄 Seu Orçamento Está Pronto!</h1>
                </div>
                <div class="content">
                    <h2>Olá {name}!</h2>
                    <p>Após analisar suas necessidades, <strong>preparamos um orçamento personalizado</strong> para seu {project_name}.</p>

                    <h3>📋 O que incluímos:</h3>
                    <ul>
                        <li>✅ Análise técnica completa</li>
                        <li>✅ Arquitetura da solução</li>
                        <li>✅ Cronograma detalhado</li>
                        <li>✅ Orçamento competitivo</li>
                        <li>✅ Suporte incluído</li>
                    </ul>

                    <p>O orçamento foi enviado em anexo neste email.</p>
                    <p>Gostaríamos de agendar uma reunião para apresentar os detalhes e tirar suas dúvidas.</p>

                    <a href="https://innexar.app/contato" class="button">Agendar Apresentação</a>
                </div>
            </div>
        </body>
        </html>
        """

        text = f"""
Olá {name}!

Seu Orçamento Está Pronto! - {project_name}

Após analisar suas necessidades, preparamos um orçamento personalizado.

O QUE INCLUÍMOS:
• Análise técnica completa
• Arquitetura da solução
• Cronograma detalhado
• Orçamento competitivo
• Suporte incluído

O orçamento foi enviado em anexo neste email.

Gostaríamos de agendar uma reunião para apresentar os detalhes.

Para agendar: https://innexar.app/contato

Atenciosamente,
Equipe Innexar
        """

        return {
            "subject": subject,
            "html": html.strip(),
            "text": text.strip()
        }

    @staticmethod
    def _default_template(vars: Dict[str, Any]) -> Dict[str, str]:
        """Template padrão para casos não especificados"""
        name = vars.get('name', 'Cliente')
        content = vars.get('content', 'Conteúdo não especificado')

        return {
            "subject": f"Mensagem da Innexar",
            "html": f"""
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                <h2>Olá {name}!</h2>
                <p>{content}</p>
                <p>Atenciosamente,<br>Equipe Innexar</p>
            </div>
            """,
            "text": f"Olá {name}!\n\n{content}\n\nAtenciosamente,\nEquipe Innexar"
        }

# Instância global
email_templates = EmailTemplates()



