#!/bin/bash

# Script para criar contas de email no Mailcow via API
# Uso: ./criar_email.sh

set -e

# Cores
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo "=========================================="
echo "  Criar Conta de Email - Mailcow"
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
DOMAIN="innexar.app"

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

# Informações da conta
read -p "Nome do usuário (ex: comercial, contato): " LOCAL_PART
read -p "Nome completo (ex: Comercial Innexar): " FULL_NAME
read -sp "Senha: " PASSWORD
echo ""
read -sp "Confirmar senha: " PASSWORD2
echo ""

if [ "$PASSWORD" != "$PASSWORD2" ]; then
    echo -e "${RED}❌ As senhas não coincidem!${NC}"
    exit 1
fi

if [ -z "$PASSWORD" ] || [ ${#PASSWORD} -lt 8 ]; then
    echo -e "${RED}❌ A senha deve ter pelo menos 8 caracteres!${NC}"
    exit 1
fi

# Quota (opcional)
read -p "Quota em MB (deixe vazio para padrão 3072MB): " QUOTA
QUOTA=${QUOTA:-3072}

# Email completo
EMAIL="${LOCAL_PART}@${DOMAIN}"

echo ""
echo -e "${YELLOW}📧 Criando conta: ${EMAIL}${NC}"
echo ""

# Criar mailbox via API
RESPONSE=$(curl -s -X POST "${MAILCOW_HOST}/api/v1/add/mailbox" \
    -H "X-API-Key: ${API_KEY}" \
    -H "Content-Type: application/json" \
    --data "{
        \"active\": \"1\",
        \"domain\": \"${DOMAIN}\",
        \"local_part\": \"${LOCAL_PART}\",
        \"name\": \"${FULL_NAME}\",
        \"authsource\": \"mailcow\",
        \"password\": \"${PASSWORD}\",
        \"password2\": \"${PASSWORD}\",
        \"quota\": \"${QUOTA}\",
        \"force_pw_update\": \"0\",
        \"tls_enforce_in\": \"1\",
        \"tls_enforce_out\": \"1\"
    }")

# Verificar resultado
SUCCESS=$(echo "$RESPONSE" | jq -r '.[0].type // "error"')
MSG=$(echo "$RESPONSE" | jq -r '.[0].msg[0] // "Erro desconhecido"')

if [ "$SUCCESS" == "success" ]; then
    echo -e "${GREEN}✅ Conta criada com sucesso!${NC}"
    echo ""
    echo -e "${GREEN}📧 Email: ${EMAIL}${NC}"
    echo -e "${GREEN}👤 Nome: ${FULL_NAME}${NC}"
    echo -e "${GREEN}💾 Quota: ${QUOTA}MB${NC}"
    echo ""
    echo "📋 Configurações para cliente de email:"
    echo "   Servidor IMAP: mail.innexar.app"
    echo "   Porta IMAP: 993 (SSL/TLS)"
    echo "   Servidor SMTP: mail.innexar.app"
    echo "   Porta SMTP: 587 (STARTTLS) ou 465 (SSL/TLS)"
    echo "   Usuário: ${EMAIL}"
    echo "   Senha: (a senha que você definiu)"
    echo ""
    echo "🌐 Acessar webmail: ${MAILCOW_HOST}"
else
    echo -e "${RED}❌ Erro ao criar conta!${NC}"
    echo ""
    echo "Resposta da API:"
    echo "$RESPONSE" | jq '.'
    exit 1
fi

