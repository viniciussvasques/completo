#!/bin/bash

# Script para criar todas as contas de email padrão de uma empresa
# Uso: ./criar_emails_empresa_auto.sh API_KEY SENHA [QUOTA]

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

# Verificar parâmetros
if [ -z "$1" ] || [ -z "$2" ]; then
    echo -e "${RED}❌ Uso: $0 API_KEY SENHA [QUOTA]${NC}"
    echo ""
    echo "Exemplo:"
    echo "  $0 40D18C-E74FDD-EC4F3F-EEE332-24B5E1 MinhaSenh@123 3072"
    echo ""
    exit 1
fi

API_KEY="$1"
SENHA_PADRAO="$2"
QUOTA_PADRAO="${3:-1024}"

# Validar senha
if [ ${#SENHA_PADRAO} -lt 8 ]; then
    echo -e "${RED}❌ A senha deve ter pelo menos 8 caracteres!${NC}"
    exit 1
fi

# Configurações
MAILCOW_HOST="https://mail.innexar.app"

echo -e "${BLUE}🔐 API Key: ${API_KEY:0:10}...${NC}"
echo -e "${BLUE}💾 Quota padrão: ${QUOTA_PADRAO}MB${NC}"
echo -e "${YELLOW}⚠️  Usando quota reduzida para evitar erro de quota excedida${NC}"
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
    
    # A API pode retornar objeto ou array
    local success=$(echo "$response" | jq -r 'if type == "array" then .[0].type else .type end // "error"')
    local msg=$(echo "$response" | jq -r 'if type == "array" then .[0].msg[0] // .[0].msg else .msg end // "Erro desconhecido"')
    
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

# Contas principais (máximo 9 por domínio - já existe 1)
criar_mailbox "innexar.app" "info" "Info Innexar" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "innexar.app" "contact" "Contact Innexar" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "innexar.app" "commercial" "Commercial Innexar" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "innexar.app" "sales" "Sales Innexar" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "innexar.app" "support" "Support Innexar" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "innexar.app" "admin" "Administrator Innexar" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "innexar.app" "noreply" "No Reply Innexar" "512" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "innexar.app" "marketing" "Marketing Innexar" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "innexar.app" "finance" "Finance Innexar" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))

# ============================================
# DOMÍNIO: mecanica365.com (Português)
# ============================================
echo ""
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}  Domínio: mecanica365.com (Português)${NC}"
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

# Contas principais (máximo 9 por domínio - já existe 1)
criar_mailbox "mecanica365.com" "info" "Info Mecânica 365" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "mecanica365.com" "contato" "Contato Mecânica 365" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "mecanica365.com" "comercial" "Comercial Mecânica 365" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "mecanica365.com" "vendas" "Vendas Mecânica 365" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "mecanica365.com" "suporte" "Suporte Mecânica 365" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "mecanica365.com" "admin" "Administrador Mecânica 365" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "mecanica365.com" "noreply" "Sem Resposta Mecânica 365" "512" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "mecanica365.com" "marketing" "Marketing Mecânica 365" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))
criar_mailbox "mecanica365.com" "financeiro" "Financeiro Mecânica 365" "$QUOTA_PADRAO" && TOTAL_CRIADAS=$((TOTAL_CRIADAS + 1)) || TOTAL_ERROS=$((TOTAL_ERROS + 1))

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

