#!/bin/bash
# Script para verificar status dos registros DNS

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}  Verificação de Registros DNS${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

# Verificar PTR IPv4
echo -e "${YELLOW}1. Verificando PTR IPv4...${NC}"
PTR_V4=$(dig +short -x 38.100.203.70 2>/dev/null)
if [ "$PTR_V4" = "mail.innexar.app." ]; then
    echo -e "${GREEN}✅ PTR IPv4 correto: $PTR_V4${NC}"
else
    echo -e "${RED}❌ PTR IPv4 incorreto: $PTR_V4${NC}"
    echo -e "${YELLOW}   Deveria ser: mail.innexar.app${NC}"
fi
echo ""

# Verificar TLSA
echo -e "${YELLOW}2. Verificando TLSA...${NC}"
TLSA=$(dig +short TLSA _25._tcp.mail.innexar.app 2>/dev/null | head -1)
if echo "$TLSA" | grep -q "4a21663b03dbe9df0dd1b007b4f1b4f56bd956a6d139953cc427b2800e71341"; then
    echo -e "${GREEN}✅ TLSA correto${NC}"
else
    echo -e "${RED}❌ TLSA incorreto ou não encontrado${NC}"
    echo -e "${YELLOW}   Valor atual: $TLSA${NC}"
fi
echo ""

# Verificar outros registros importantes
echo -e "${YELLOW}3. Verificando outros registros...${NC}"

# MX
MX=$(dig +short MX innexar.app 2>/dev/null | grep -o "mail.innexar.app" | head -1)
if [ "$MX" = "mail.innexar.app" ]; then
    echo -e "${GREEN}✅ MX record correto${NC}"
else
    echo -e "${RED}❌ MX record incorreto${NC}"
fi

# A record
A=$(dig +short A mail.innexar.app 2>/dev/null | head -1)
if [ "$A" = "38.100.203.70" ]; then
    echo -e "${GREEN}✅ A record correto: $A${NC}"
else
    echo -e "${RED}❌ A record incorreto: $A${NC}"
fi

echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
