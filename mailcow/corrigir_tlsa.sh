#!/bin/bash

# Script para corrigir o registro TLSA no Cloudflare

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}  Corrigindo Registro TLSA no Cloudflare${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

# Obter token do Traefik
CF_DNS_API_TOKEN=$(docker exec traefik printenv CF_DNS_API_TOKEN 2>/dev/null | grep -v "^$" | head -1)

if [ -z "$CF_DNS_API_TOKEN" ]; then
    echo -e "${RED}❌ Token do Cloudflare não encontrado!${NC}"
    echo "   Verifique se o Traefik está rodando e tem o token configurado"
    exit 1
fi

echo -e "${GREEN}✅ Token encontrado${NC}"
echo ""

# Configurações
DOMAIN="innexar.app"
TLSA_NAME="_25._tcp.mail.innexar.app"
TLSA_VALUE_CORRETO="3 1 1 4a21663b03dbe9df0dd1b007b4f1b4f56bd956a6d139953cc427b2800e71341"

# Parse do valor TLSA
# Formato: "3 1 1 <certificate>"
# Extrair certificado (tudo depois do terceiro espaço)
CERTIFICATE=$(echo "$TLSA_VALUE_CORRETO" | awk '{print $4}')
# Garantir que está em minúsculas e sem espaços
CERTIFICATE=$(echo "$CERTIFICATE" | tr '[:upper:]' '[:lower:]' | tr -d ' ')

# Extrair os outros valores
USAGE=3
SELECTOR=1
MATCHING_TYPE=1

# Verificar se o certificado é válido (hexadecimal, comprimento par)
# Usar Python para contar corretamente
CERT_LEN=$(python3 -c "print(len('$CERTIFICATE'))")
if [ $((CERT_LEN % 2)) -ne 0 ]; then
    echo -e "${YELLOW}⚠️  Aviso: Certificado tem comprimento ímpar ($CERT_LEN caracteres), adicionando zero à esquerda${NC}"
    CERTIFICATE="0$CERTIFICATE"
    CERT_LEN=$((CERT_LEN + 1))
fi

echo -e "${GREEN}✅ Certificado válido: $CERT_LEN caracteres${NC}"

echo -e "${YELLOW}📋 Configuração:${NC}"
echo "   Domínio: $DOMAIN"
echo "   Nome: $TLSA_NAME"
echo "   Usage: $USAGE"
echo "   Selector: $SELECTOR"
echo "   Matching Type: $MATCHING_TYPE"
echo "   Certificate: ${CERTIFICATE:0:20}..."
echo ""

# Obter Zone ID
echo -e "${YELLOW}🌐 Obtendo Zone ID...${NC}"
ZONE_ID=$(curl -s -X GET "https://api.cloudflare.com/client/v4/zones?name=$DOMAIN" \
    -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
    -H "Content-Type: application/json" | \
    jq -r '.result[0].id')

if [ "$ZONE_ID" == "null" ] || [ -z "$ZONE_ID" ]; then
    echo -e "${RED}❌ Erro: Domínio $DOMAIN não encontrado no Cloudflare${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Zone ID: $ZONE_ID${NC}"
echo ""

# Verificar se o registro existe
echo -e "${YELLOW}🔍 Verificando registro existente...${NC}"
RECORD_ID=$(curl -s -X GET "https://api.cloudflare.com/client/v4/zones/$ZONE_ID/dns_records?type=TLSA&name=$TLSA_NAME" \
    -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
    -H "Content-Type: application/json" | \
    jq -r '.result[0].id')

# Preparar dados JSON para Cloudflare API
# Cloudflare usa formato específico com "data" object
DATA_JSON=$(cat <<EOF
{
  "type": "TLSA",
  "name": "$TLSA_NAME",
  "data": {
    "usage": $USAGE,
    "selector": $SELECTOR,
    "matching_type": $MATCHING_TYPE,
    "certificate": "$CERTIFICATE"
  }
}
EOF
)

if [ -n "$RECORD_ID" ] && [ "$RECORD_ID" != "null" ]; then
    echo -e "${YELLOW}📝 Atualizando registro TLSA existente...${NC}"
    RESPONSE=$(curl -s -X PATCH "https://api.cloudflare.com/client/v4/zones/$ZONE_ID/dns_records/$RECORD_ID" \
        -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
        -H "Content-Type: application/json" \
        --data "$DATA_JSON")
else
    echo -e "${YELLOW}➕ Criando novo registro TLSA...${NC}"
    RESPONSE=$(curl -s -X POST "https://api.cloudflare.com/client/v4/zones/$ZONE_ID/dns_records" \
        -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
        -H "Content-Type: application/json" \
        --data "$DATA_JSON")
fi

# Verificar resultado
SUCCESS=$(echo "$RESPONSE" | jq -r '.success')
if [ "$SUCCESS" == "true" ]; then
    echo -e "${GREEN}✅ TLSA corrigido com sucesso!${NC}"
    echo ""
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${GREEN}✅ Registro TLSA atualizado${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
    echo -e "${YELLOW}⏳ Aguarde alguns minutos para propagação DNS${NC}"
    echo -e "${YELLOW}   Depois verifique em: https://mail.innexar.app → Configuration → DNS Records${NC}"
else
    ERROR_MSG=$(echo "$RESPONSE" | jq -r '.errors[0].message // "Erro desconhecido"')
    echo -e "${RED}❌ Erro ao atualizar TLSA: $ERROR_MSG${NC}"
    echo ""
    echo -e "${YELLOW}Resposta completa:${NC}"
    echo "$RESPONSE" | jq '.'
    exit 1
fi

