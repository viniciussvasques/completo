#!/bin/bash

# Script para verificar status do Mailcow
# Uso: ./verificar_mailcow.sh

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}  Verificação do Mailcow${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

cd /projetos/mailcow || exit 1

# 1. Verificar containers
echo -e "${YELLOW}1. Verificando containers...${NC}"
if docker compose ps | grep -q "Up"; then
    echo -e "${GREEN}✅ Containers estão rodando${NC}"
    docker compose ps | grep "Up" | wc -l | xargs echo "   Containers ativos:"
else
    echo -e "${RED}❌ Alguns containers não estão rodando${NC}"
    docker compose ps | grep -v "Up"
fi
echo ""

# 2. Verificar portas
echo -e "${YELLOW}2. Verificando portas...${NC}"

check_port() {
    local port=$1
    local name=$2
    if nc -zv mail.innexar.app "$port" >/dev/null 2>&1; then
        echo -e "${GREEN}✅ Porta $port ($name) está aberta${NC}"
        return 0
    else
        echo -e "${RED}❌ Porta $port ($name) não está acessível${NC}"
        return 1
    fi
}

check_port 993 "IMAP SSL"
check_port 587 "SMTP STARTTLS"
check_port 465 "SMTP SSL"
check_port 143 "IMAP"
check_port 25 "SMTP"
echo ""

# 3. Verificar painel web
echo -e "${YELLOW}3. Verificando painel web...${NC}"
HTTP_CODE=$(curl -k -s -o /dev/null -w "%{http_code}" https://mail.innexar.app 2>/dev/null)
if [ "$HTTP_CODE" = "200" ] || [ "$HTTP_CODE" = "302" ]; then
    echo -e "${GREEN}✅ Painel web acessível (HTTP $HTTP_CODE)${NC}"
else
    echo -e "${RED}❌ Painel web não acessível (HTTP $HTTP_CODE)${NC}"
fi
echo ""

# 4. Verificar DNS
echo -e "${YELLOW}4. Verificando DNS...${NC}"

check_dns() {
    local record=$1
    local type=$2
    local expected=$3
    
    if command -v dig >/dev/null 2>&1; then
        result=$(dig +short "$type" "$record" 2>/dev/null | head -1)
        if [ -n "$result" ]; then
            echo -e "${GREEN}✅ $record ($type): $result${NC}"
            if [ -n "$expected" ] && [[ "$result" == *"$expected"* ]]; then
                echo -e "${GREEN}   ✓ Valor esperado encontrado${NC}"
            fi
            return 0
        else
            echo -e "${RED}❌ $record ($type): Não encontrado${NC}"
            return 1
        fi
    else
        echo -e "${YELLOW}⚠️  dig não encontrado, pulando verificação DNS${NC}"
        return 2
    fi
}

check_dns "mail.innexar.app" "A" ""
check_dns "innexar.app" "MX" "mail.innexar.app"
check_dns "innexar.app" "TXT" "spf"
check_dns "autodiscover.innexar.app" "A" ""
echo ""

# 5. Verificar certificado SSL
echo -e "${YELLOW}5. Verificando certificado SSL...${NC}"
if command -v openssl >/dev/null 2>&1; then
    CERT_INFO=$(echo | openssl s_client -connect mail.innexar.app:993 -servername mail.innexar.app 2>/dev/null | openssl x509 -noout -dates -subject 2>/dev/null)
    if [ -n "$CERT_INFO" ]; then
        echo -e "${GREEN}✅ Certificado SSL válido${NC}"
        echo "$CERT_INFO" | sed 's/^/   /'
    else
        echo -e "${RED}❌ Não foi possível verificar o certificado${NC}"
    fi
else
    echo -e "${YELLOW}⚠️  openssl não encontrado, pulando verificação de certificado${NC}"
fi
echo ""

# 6. Verificar logs de erros recentes
echo -e "${YELLOW}6. Verificando erros recentes nos logs...${NC}"
ERROR_COUNT=$(docker compose logs --tail=100 2>/dev/null | grep -i "error\|fatal" | wc -l)
if [ "$ERROR_COUNT" -eq 0 ]; then
    echo -e "${GREEN}✅ Nenhum erro encontrado nos logs recentes${NC}"
else
    echo -e "${YELLOW}⚠️  Encontrados $ERROR_COUNT erros nos logs recentes${NC}"
    echo -e "${YELLOW}   Execute 'docker compose logs --tail=50 | grep -i error' para ver detalhes${NC}"
fi
echo ""

# Resumo
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}  Resumo da Verificação${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "${GREEN}✅ Verificação concluída!${NC}"
echo ""
echo -e "Para mais detalhes, consulte: ${BLUE}VERIFICAR_MAILCOW.md${NC}"
echo ""





