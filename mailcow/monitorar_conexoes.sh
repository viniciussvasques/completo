#!/bin/bash

# Script para monitorar tentativas de conexão do Outlook em tempo real

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}  Monitorando Conexões do Mailcow${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "${YELLOW}📧 Monitorando IMAP (Dovecot) e SMTP (Postfix)...${NC}"
echo -e "${CYAN}Pressione Ctrl+C para parar${NC}"
echo ""

cd /projetos/mailcow || exit 1

# Monitorar logs em tempo real
docker compose logs -f --tail=0 dovecot-mailcow postfix-mailcow 2>&1 | while IFS= read -r line; do
    # Filtrar apenas linhas relevantes
    if echo "$line" | grep -qiE "(imap-login|smtp|auth|login|connect|fail|error|authentication|user=)"; then
        # Destacar diferentes tipos de mensagens
        if echo "$line" | grep -qiE "(failed|error|reject|denied)"; then
            echo -e "${RED}❌ $line${NC}"
        elif echo "$line" | grep -qiE "(login|auth.*success|authenticated)"; then
            echo -e "${GREEN}✅ $line${NC}"
        elif echo "$line" | grep -qiE "(connect|connection)"; then
            echo -e "${CYAN}🔌 $line${NC}"
        else
            echo -e "${YELLOW}📋 $line${NC}"
        fi
    fi
done





