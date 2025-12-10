#!/bin/bash

# Script para criar múltiplas contas de email no Mailcow via API
# Uso: ./criar_emails_multiplos.sh

set -e

# Cores
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo "=========================================="
echo "  Criar Múltiplas Contas de Email"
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
echo -e "${YELLOW}📝 Modo de criação:${NC}"
echo "1. Criar contas uma por uma (interativo)"
echo "2. Criar contas de um arquivo CSV"
read -p "Escolha (1 ou 2): " MODO

if [ "$MODO" == "1" ]; then
    # Modo interativo
    CONTADOR=0
    while true; do
        echo ""
        echo -e "${BLUE}--- Conta #$((CONTADOR + 1)) ---${NC}"
        read -p "Nome do usuário (ex: comercial) ou 'sair' para terminar: " LOCAL_PART
        
        if [ "$LOCAL_PART" == "sair" ] || [ -z "$LOCAL_PART" ]; then
            break
        fi
        
        read -p "Nome completo: " FULL_NAME
        read -sp "Senha: " PASSWORD
        echo ""
        read -sp "Confirmar senha: " PASSWORD2
        echo ""
        
        if [ "$PASSWORD" != "$PASSWORD2" ]; then
            echo -e "${RED}❌ As senhas não coincidem! Pulando...${NC}"
            continue
        fi
        
        if [ -z "$PASSWORD" ] || [ ${#PASSWORD} -lt 8 ]; then
            echo -e "${RED}❌ A senha deve ter pelo menos 8 caracteres! Pulando...${NC}"
            continue
        fi
        
        read -p "Quota em MB (padrão 3072): " QUOTA
        QUOTA=${QUOTA:-3072}
        
        EMAIL="${LOCAL_PART}@${DOMAIN}"
        
        echo -e "${YELLOW}📧 Criando: ${EMAIL}...${NC}"
        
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
        
        SUCCESS=$(echo "$RESPONSE" | jq -r '.[0].type // "error"')
        
        if [ "$SUCCESS" == "success" ]; then
            echo -e "${GREEN}✅ ${EMAIL} criado!${NC}"
            CONTADOR=$((CONTADOR + 1))
        else
            MSG=$(echo "$RESPONSE" | jq -r '.[0].msg[0] // "Erro desconhecido"')
            echo -e "${RED}❌ Erro: ${MSG}${NC}"
        fi
    done
    
    echo ""
    echo -e "${GREEN}✅ Total de contas criadas: ${CONTADOR}${NC}"
    
elif [ "$MODO" == "2" ]; then
    # Modo CSV
    echo ""
    read -p "Caminho do arquivo CSV: " CSV_FILE
    
    if [ ! -f "$CSV_FILE" ]; then
        echo -e "${RED}❌ Arquivo não encontrado!${NC}"
        exit 1
    fi
    
    echo ""
    echo -e "${YELLOW}📋 Formato do CSV (uma conta por linha):${NC}"
    echo "local_part,nome_completo,senha,quota"
    echo "Exemplo: comercial,Comercial Innexar,senha123,3072"
    echo ""
    read -p "Pressione Enter para continuar..."
    
    CONTADOR=0
    ERROS=0
    
    while IFS=',' read -r LOCAL_PART FULL_NAME PASSWORD QUOTA; do
        # Remover espaços
        LOCAL_PART=$(echo "$LOCAL_PART" | xargs)
        FULL_NAME=$(echo "$FULL_NAME" | xargs)
        PASSWORD=$(echo "$PASSWORD" | xargs)
        QUOTA=$(echo "$QUOTA" | xargs)
        QUOTA=${QUOTA:-3072}
        
        if [ -z "$LOCAL_PART" ]; then
            continue
        fi
        
        EMAIL="${LOCAL_PART}@${DOMAIN}"
        
        echo -e "${YELLOW}📧 Criando: ${EMAIL}...${NC}"
        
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
        
        SUCCESS=$(echo "$RESPONSE" | jq -r '.[0].type // "error"')
        
        if [ "$SUCCESS" == "success" ]; then
            echo -e "${GREEN}✅ ${EMAIL} criado!${NC}"
            CONTADOR=$((CONTADOR + 1))
        else
            MSG=$(echo "$RESPONSE" | jq -r '.[0].msg[0] // "Erro desconhecido"')
            echo -e "${RED}❌ Erro ao criar ${EMAIL}: ${MSG}${NC}"
            ERROS=$((ERROS + 1))
        fi
    done < "$CSV_FILE"
    
    echo ""
    echo -e "${GREEN}✅ Total de contas criadas: ${CONTADOR}${NC}"
    if [ $ERROS -gt 0 ]; then
        echo -e "${RED}❌ Total de erros: ${ERROS}${NC}"
    fi
else
    echo -e "${RED}❌ Opção inválida!${NC}"
    exit 1
fi

echo ""
echo -e "${BLUE}📋 Configurações para clientes de email:${NC}"
echo "   Servidor IMAP: mail.innexar.app:993 (SSL/TLS)"
echo "   Servidor SMTP: mail.innexar.app:587 (STARTTLS) ou 465 (SSL/TLS)"
echo "   Webmail: ${MAILCOW_HOST}"
echo ""

