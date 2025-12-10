#!/bin/bash

# Script para atualizar SPF incluindo SendGrid
# Uso: ./atualizar_spf_sendgrid.sh

set -e

echo "═══════════════════════════════════════════════════════════════"
echo "  ATUALIZAR SPF COM SENDGRID - CLOUDFLARE"
echo "═══════════════════════════════════════════════════════════════"
echo ""

# Verificar se jq está instalado
if ! command -v jq &> /dev/null; then
    echo "❌ Erro: jq não está instalado"
    echo "Instale com: sudo apt-get install jq -y"
    exit 1
fi

# Obter token do Cloudflare
CF_DNS_API_TOKEN=$(docker exec traefik printenv CF_DNS_API_TOKEN 2>/dev/null | grep -v "^$" | head -1)

if [ -z "$CF_DNS_API_TOKEN" ]; then
    echo "Token não encontrado no Traefik."
    read -p "Cole o CF_DNS_API_TOKEN aqui: " CF_DNS_API_TOKEN
    if [ -z "$CF_DNS_API_TOKEN" ]; then
        echo "❌ Token não pode estar vazio!"
        exit 1
    fi
fi

DOMAIN="innexar.app"
ZONE_ID=$(curl -s -X GET "https://api.cloudflare.com/client/v4/zones?name=$DOMAIN" \
    -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
    -H "Content-Type: application/json" | \
    jq -r '.result[0].id')

if [ "$ZONE_ID" == "null" ] || [ -z "$ZONE_ID" ]; then
    echo "❌ Erro: Não foi possível obter Zone ID"
    exit 1
fi

# Buscar registro SPF existente
SPF_RECORD=$(curl -s -X GET "https://api.cloudflare.com/client/v4/zones/$ZONE_ID/dns_records?type=TXT&name=$DOMAIN" \
    -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
    -H "Content-Type: application/json" | \
    jq -r '.result[] | select(.content | contains("v=spf1")) | {id: .id, content: .content}')

if [ -z "$SPF_RECORD" ]; then
    echo "⚠️  Nenhum registro SPF encontrado. Criando novo..."
    NEW_SPF="v=spf1 mx a:mail.innexar.app include:sendgrid.net ~all"
    
    response=$(curl -s -X POST "https://api.cloudflare.com/client/v4/zones/$ZONE_ID/dns_records" \
        -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
        -H "Content-Type: application/json" \
        -d "{
            \"type\": \"TXT\",
            \"name\": \"$DOMAIN\",
            \"content\": \"$NEW_SPF\",
            \"ttl\": 3600
        }")
    
    success=$(echo "$response" | jq -r '.success')
    if [ "$success" == "true" ]; then
        echo "✅ SPF criado com SendGrid: $NEW_SPF"
    else
        echo "❌ Erro ao criar SPF"
        echo "$response" | jq -r '.errors[]?.message'
        exit 1
    fi
else
    RECORD_ID=$(echo "$SPF_RECORD" | jq -r '.id')
    OLD_CONTENT=$(echo "$SPF_RECORD" | jq -r '.content')
    
    echo "📋 SPF atual: $OLD_CONTENT"
    echo ""
    
    # Verificar se já inclui sendgrid
    if echo "$OLD_CONTENT" | grep -q "include:sendgrid.net"; then
        echo "✅ SPF já inclui SendGrid!"
        exit 0
    fi
    
    # Adicionar include:sendgrid.net
    if echo "$OLD_CONTENT" | grep -q "~all"; then
        NEW_SPF=$(echo "$OLD_CONTENT" | sed 's/~all/include:sendgrid.net ~all/')
    elif echo "$OLD_CONTENT" | grep -q "-all"; then
        NEW_SPF=$(echo "$OLD_CONTENT" | sed 's/-all/include:sendgrid.net -all/')
    else
        NEW_SPF="${OLD_CONTENT} include:sendgrid.net ~all"
    fi
    
    echo "📝 Novo SPF: $NEW_SPF"
    echo ""
    
    response=$(curl -s -X PUT "https://api.cloudflare.com/client/v4/zones/$ZONE_ID/dns_records/$RECORD_ID" \
        -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
        -H "Content-Type: application/json" \
        -d "{
            \"type\": \"TXT\",
            \"name\": \"$DOMAIN\",
            \"content\": \"$NEW_SPF\",
            \"ttl\": 3600
        }")
    
    success=$(echo "$response" | jq -r '.success')
    if [ "$success" == "true" ]; then
        echo "✅ SPF atualizado com SendGrid!"
        echo "   Antes: $OLD_CONTENT"
        echo "   Depois: $NEW_SPF"
    else
        echo "❌ Erro ao atualizar SPF"
        echo "$response" | jq -r '.errors[]?.message'
        exit 1
    fi
fi

echo ""
echo "═══════════════════════════════════════════════════════════════"

