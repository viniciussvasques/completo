# 🚀 Innexar - Projeto Completo

Repositório contendo todos os projetos da Innexar:

## 📁 Estrutura do Projeto

### `innexar-crm/`
CRM completo desenvolvido com:
- **Backend**: FastAPI (Python)
- **Frontend**: Next.js 14 + TypeScript + Tailwind CSS
- **Features**: Gestão de contatos, oportunidades, atividades, IA integrada, análise de leads, etc.

### `site-innexar/`
Site institucional da Innexar:
- Next.js com internacionalização (i18n)
- Suporte para PT, EN, ES
- Chat com IA integrado
- Formulários de contato

### `mailcow/`
Configuração do Mailcow para email:
- Docker Compose
- Servidor de email completo
- Interface web de gerenciamento

### `traefik/`
Reverse proxy e load balancer:
- Configuração com Let's Encrypt
- SSL automático
- Roteamento de serviços

## 🛠️ Tecnologias

- **Frontend**: Next.js, React, TypeScript, Tailwind CSS
- **Backend**: FastAPI, Python, SQLAlchemy, PostgreSQL
- **Infraestrutura**: Docker, Docker Compose, Traefik
- **Email**: Mailcow
- **IA**: Integração com múltiplos provedores (OpenAI, Google, Ollama, etc.)

## 📝 Documentação

Consulte os arquivos `.md` em cada pasta para documentação específica:
- `innexar-crm/README.md` - Documentação do CRM
- `innexar-crm/CONFIGURAR_OLLAMA_LOCAL.md` - Configuração do Ollama
- `traefik/README.md` - Configuração do Traefik

## 🔐 Segurança

⚠️ **IMPORTANTE**: Este repositório não contém:
- Arquivos `.env` com credenciais
- Chaves de API
- Certificados SSL
- Dados sensíveis

Todos os arquivos sensíveis estão no `.gitignore`.

## 📦 Como Fazer Push

Se o push automático não funcionar, você precisará autenticar:

```bash
# Opção 1: Usar Personal Access Token
git push -u origin main
# Quando pedir credenciais, use seu username e o token como senha

# Opção 2: Configurar SSH
git remote set-url origin git@github.com:viniciussvasques/completo.git
git push -u origin main
```

## 📄 Licença

Proprietário - Innexar

