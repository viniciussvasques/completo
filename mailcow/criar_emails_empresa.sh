#!/bin/bash

# Script para criar todas as contas de email padrão de uma empresa
# Domínios: innexar.app (inglês) e mecanica365.com (português)

set -e

# Cores
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo "=========================================="
echo "  Criar Contas de Email Padrão - Empresa"
echo "=========================================="
echo ""

# Verificar se jq está instalado
if ! command -v jq &> /dev/null; then
    echo -e "${RED}❌ Erro: jq não está instalado${NC}"
    echo "Instale com: sudo apt-get install jq"
    exit 1
fi

# Configurações
MAILCOW_HOST="https://mail.innexar.app"

# Obter API Key
echo -e "${BLUE}📋 Para obter a API Key do Mailcow:${NC}"
echo "1. Acesse: ${MAILCOW_HOST}"
echo "2. Faça login como administrador"
echo "3. Vá em: Configuration → Access → Edit administrator details → API"
echo "4. Crie uma API Key (read-write)"
echo "5. Adicione seu IP à whitelist"
echo ""

read -p "Cole a API Key aqui: " API_KEY

if [ -z "$API_KEY" ]; then
    echo -e "${RED}❌ API Key não pode estar vazia!${NC}"
    exit 1
fi

echo ""
read -sp "Senha padrão para todas as contas (mínimo 8 caracteres): " SENHA_PADRAO
echo ""

if [ -z "$SENHA_PADRAO" ] || [ ${#SENHA_PADRAO} -lt 8 ]; then
    echo -e "${RED}❌ A senha deve ter pelo menos 8 caracteres!${NC}"
    exit 1
fi

read -sp "Confirmar senha: " SENHA_CONFIRM
echo ""

if [ "$SENHA_PADRAO" != "$SENHA_CONFIRM" ]; then
    echo -e "${RED}❌ As senhas não coincidem!${NC}"
    exit 1
fi

read -p "Quota padrão em MB (deixe vazio para 3072MB): " QUOTA_PADRAO
QUOTA_PADRAO=${QUOTA_PADRAO:-3072}

echo ""
echo -e "${YELLOW}📧 Criando contas de email...${NC}"
echo ""

# Função para criar mailbox
criar_mailbox() {
    local domain=$1
    local local_part=$2
    local name=$3
    local quota=$4
    
    local email="${local_part}@${domain}"
    
    echo -e "${BLUE}📧 Criando: ${email}...${NC}"
    
    local response=$(curl -s -X POST "${MAILCOW_HOST}/api/v1/add/mailbox" \
        -H "X-API-Key: ${API_KEY}" \
        -H "Content-Type: application/json" \
        --data "{
            \"active\": \"1\",
            \"domain\": \"${domain}\",
            \"local_part\": \"${local_part}\",
            \"name\": \"${name}\",
            \"authsource\": \"mailcow\",
            \"password\": \"${SENHA_PADRAO}\",
            \"password2\": \"${SENHA_PADRAO}\",
            \"quota\": \"${quota}\",
            \"force_pw_update\": \"0\",
            \"tls_enforce_in\": \"1\",
            \"tls_enforce_out\": \"1\"
        }")
    
    local success=$(echo "$response" | jq -r '.[0].type // "error"')
    local msg=$(echo "$response" | jq -r '.[0].msg[0] // "Erro desconhecido"')
    
    if [ "$success" == "success" ]; then
        echo -e "${GREEN}✅ ${email} criado!${NC}"
        return 0
    else
        # Se já existe, considerar sucesso
        if echo "$msg" | grep -qi "already exists\|já existe"; then
            echo -e "${YELLOW}⚠️  ${email} já existe${NC}"
            return 0
        else
            echo -e "${RED}❌ Erro ao criar ${email}: ${msg}${NC}"
            return 1
        fi
    fi
}

# Contadores
TOTAL_CRIADAS=0
TOTAL_ERROS=0

# ============================================
# DOMÍNIO: innexar.app (Inglês)
# ============================================
echo ""
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}  Domínio: innexar.app (English)${NC}"
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

# Contas principais
criar_mailbox "innexar.app" "info" "Info Innexar" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "innexar.app" "contact" "Contact Innexar" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "innexar.app" "commercial" "Commercial Innexar" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "innexar.app" "sales" "Sales Innexar" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "innexar.app" "support" "Support Innexar" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "innexar.app" "help" "Help Desk Innexar" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "innexar.app" "admin" "Administrator Innexar" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "innexar.app" "noreply" "No Reply Innexar" "1024" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "innexar.app" "no-reply" "No Reply Innexar" "1024" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))

# Contas de departamentos
criar_mailbox "innexar.app" "marketing" "Marketing Innexar" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "innexar.app" "finance" "Finance Innexar" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "innexar.app" "hr" "Human Resources Innexar" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "innexar.app" "it" "IT Department Innexar" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "innexar.app" "billing" "Billing Innexar" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "innexar.app" "accounts" "Accounts Innexar" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))

# ============================================
# DOMÍNIO: mecanica365.com (Português)
# ============================================
echo ""
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}  Domínio: mecanica365.com (Português)${NC}"
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

# Contas principais
criar_mailbox "mecanica365.com" "info" "Info Mecânica 365" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "mecanica365.com" "contato" "Contato Mecânica 365" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "mecanica365.com" "comercial" "Comercial Mecânica 365" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "mecanica365.com" "vendas" "Vendas Mecânica 365" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "mecanica365.com" "suporte" "Suporte Mecânica 365" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "mecanica365.com" "atendimento" "Atendimento Mecânica 365" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "mecanica365.com" "admin" "Administrador Mecânica 365" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "mecanica365.com" "noreply" "Sem Resposta Mecânica 365" "1024" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "mecanica365.com" "no-reply" "Sem Resposta Mecânica 365" "1024" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))

# Contas de departamentos
criar_mailbox "mecanica365.com" "marketing" "Marketing Mecânica 365" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "mecanica365.com" "financeiro" "Financeiro Mecânica 365" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "mecanica365.com" "rh" "Recursos Humanos Mecânica 365" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "mecanica365.com" "ti" "TI Mecânica 365" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "mecanica365.com" "cobranca" "Cobrança Mecânica 365" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "mecanica365.com" "contas" "Contas Mecânica 365" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))

# Resumo
echo ""
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}✅ Processo concluído!${NC}"
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "${GREEN}📊 Total de contas criadas: ${TOTAL_CRIADAS}${NC}"
if [ $TOTAL_ERROS -gt 0 ]; then
    echo -e "${RED}❌ Total de erros: ${TOTAL_ERROS}${NC}"
fi
echo ""

# Listar contas criadas
echo -e "${BLUE}📋 Contas criadas para innexar.app:${NC}"
echo "   - info@innexar.app"
echo "   - contact@innexar.app"
echo "   - commercial@innexar.app"
echo "   - sales@innexar.app"
echo "   - support@innexar.app"
echo "   - help@innexar.app"
echo "   - admin@innexar.app"
echo "   - noreply@innexar.app / no-reply@innexar.app"
echo "   - marketing@innexar.app"
echo "   - finance@innexar.app"
echo "   - hr@innexar.app"
echo "   - it@innexar.app"
echo "   - billing@innexar.app"
echo "   - accounts@innexar.app"
echo ""

echo -e "${BLUE}📋 Contas criadas para mecanica365.com:${NC}"
echo "   - info@mecanica365.com"
echo "   - contato@mecanica365.com"
echo "   - comercial@mecanica365.com"
echo "   - vendas@mecanica365.com"
echo "   - suporte@mecanica365.com"
echo "   - atendimento@mecanica365.com"
echo "   - admin@mecanica365.com"
echo "   - noreply@mecanica365.com / no-reply@mecanica365.com"
echo "   - marketing@mecanica365.com"
echo "   - financeiro@mecanica365.com"
echo "   - rh@mecanica365.com"
echo "   - ti@mecanica365.com"
echo "   - cobranca@mecanica365.com"
echo "   - contas@mecanica365.com"
echo ""

echo -e "${YELLOW}🔐 Senha padrão para todas as contas: ${SENHA_PADRAO}${NC}"
echo ""
echo -e "${BLUE}📋 Configurações para cliente de email:${NC}"
echo "   Servidor IMAP: mail.innexar.app:993 (SSL/TLS)"
echo "   Servidor SMTP: mail.innexar.app:587 (STARTTLS) ou 465 (SSL/TLS)"
echo "   Webmail: ${MAILCOW_HOST}"
echo ""
echo -e "${GREEN}✅ Todas as contas estão prontas para uso!${NC}"
echo ""

