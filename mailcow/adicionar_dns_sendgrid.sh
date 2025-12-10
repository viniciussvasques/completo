#!/bin/bash

# Script para adicionar registros DNS do SendGrid no Cloudflare
# Uso: ./adicionar_dns_sendgrid.sh

set -e

echo "═══════════════════════════════════════════════════════════════"
echo "  ADICIONAR REGISTROS DNS DO SENDGRID - CLOUDFLARE"
echo "═══════════════════════════════════════════════════════════════"
echo ""

# Verificar se jq está instalado
if ! command -v jq &> /dev/null; then
    echo "❌ Erro: jq não está instalado"
    echo "Instale com: sudo apt-get install jq -y"
    exit 1
fi

# Obter token do Cloudflare
echo "🔐 Configurando autenticação Cloudflare..."
echo ""

# Tentar obter do Traefik primeiro
CF_DNS_API_TOKEN=$(docker exec traefik printenv CF_DNS_API_TOKEN 2>/dev/null | grep -v "^$" | head -1)

# Se não encontrou, pedir ao usuário
if [ -z "$CF_DNS_API_TOKEN" ]; then
    echo "Token não encontrado no Traefik."
    echo ""
    echo "📋 Para obter o token:"
    echo "1. Acesse: https://dash.cloudflare.com/profile/api-tokens"
    echo "2. Clique em 'Create Token'"
    echo "3. Use o template 'Edit zone DNS' para innexar.app"
    echo "4. Copie o token (será mostrado apenas uma vez!)"
    echo ""
    read -p "Cole o CF_DNS_API_TOKEN aqui: " CF_DNS_API_TOKEN
    
    if [ -z "$CF_DNS_API_TOKEN" ]; then
        echo "❌ Token não pode estar vazio!"
        exit 1
    fi
fi

echo "✅ Token configurado"
echo ""

# Configurações
DOMAIN="innexar.app"

# Função para obter Zone ID
get_zone_id() {
    local zone_id=$(curl -s -X GET "https://api.cloudflare.com/client/v4/zones?name=$DOMAIN" \
        -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
        -H "Content-Type: application/json" | \
        jq -r '.result[0].id')
    
    if [ "$zone_id" == "null" ] || [ -z "$zone_id" ]; then
        echo ""
        return 1
    fi
    echo "$zone_id"
}

# Função para verificar se registro existe
record_exists() {
    local zone_id=$1
    local type=$2
    local name=$3
    
    local exists=$(curl -s -X GET "https://api.cloudflare.com/client/v4/zones/$zone_id/dns_records?type=$type&name=$name" \
        -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
        -H "Content-Type: application/json" | \
        jq -r '.result | length')
    
    if [ "$exists" -gt 0 ]; then
        return 0
    fi
    return 1
}

# Função para adicionar ou atualizar registro
add_or_update_record() {
    local zone_id=$1
    local type=$2
    local name=$3
    local content=$4
    local ttl=3600
    
    # Verificar se já existe
    local existing_id=$(curl -s -X GET "https://api.cloudflare.com/client/v4/zones/$zone_id/dns_records?type=$type&name=$name" \
        -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
        -H "Content-Type: application/json" | \
        jq -r '.result[0].id // empty')
    
    if [ -n "$existing_id" ]; then
        echo "  ⚠️  Registro já existe, atualizando..."
        local response=$(curl -s -X PUT "https://api.cloudflare.com/client/v4/zones/$zone_id/dns_records/$existing_id" \
            -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
            -H "Content-Type: application/json" \
            -d "{
                \"type\": \"$type\",
                \"name\": \"$name\",
                \"content\": \"$content\",
                \"ttl\": $ttl
            }")
        
        local success=$(echo "$response" | jq -r '.success')
        if [ "$success" == "true" ]; then
            echo "  ✅ Registro atualizado: $name"
            return 0
        else
            echo "  ❌ Erro ao atualizar: $name"
            echo "$response" | jq -r '.errors[]?.message // .message // "Erro desconhecido"'
            return 1
        fi
    else
        echo "  ➕ Adicionando novo registro..."
        local response=$(curl -s -X POST "https://api.cloudflare.com/client/v4/zones/$zone_id/dns_records" \
            -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
            -H "Content-Type: application/json" \
            -d "{
                \"type\": \"$type\",
                \"name\": \"$name\",
                \"content\": \"$content\",
                \"ttl\": $ttl
            }")
        
        local success=$(echo "$response" | jq -r '.success')
        if [ "$success" == "true" ]; then
            echo "  ✅ Registro adicionado: $name"
            return 0
        else
            echo "  ❌ Erro ao adicionar: $name"
            echo "$response" | jq -r '.errors[]?.message // .message // "Erro desconhecido"'
            return 1
        fi
    fi
}

# Obter Zone ID
echo "🔍 Obtendo Zone ID para $DOMAIN..."
ZONE_ID=$(get_zone_id "$DOMAIN")

if [ -z "$ZONE_ID" ]; then
    echo "❌ Erro: Não foi possível obter Zone ID para $DOMAIN"
    echo "Verifique se o token tem permissões e se o domínio está no Cloudflare"
    exit 1
fi

echo "✅ Zone ID: $ZONE_ID"
echo ""

# Adicionar registros do SendGrid
echo "📝 Adicionando registros DNS do SendGrid..."
echo ""

# 1. CNAME: em9640.innexar.app
echo "1. CNAME: em9640.innexar.app"
add_or_update_record "$ZONE_ID" "CNAME" "em9640.innexar.app" "u57693867.wl118.sendgrid.net"
echo ""

# 2. CNAME: s1._domainkey.innexar.app
echo "2. CNAME: s1._domainkey.innexar.app"
add_or_update_record "$ZONE_ID" "CNAME" "s1._domainkey.innexar.app" "s1.domainkey.u57693867.wl118.sendgrid.net"
echo ""

# 3. CNAME: s2._domainkey.innexar.app
echo "3. CNAME: s2._domainkey.innexar.app"
add_or_update_record "$ZONE_ID" "CNAME" "s2._domainkey.innexar.app" "s2.domainkey.u57693867.wl118.sendgrid.net"
echo ""

# 4. TXT: _dmarc.innexar.app
echo "4. TXT: _dmarc.innexar.app"
add_or_update_record "$ZONE_ID" "TXT" "_dmarc.innexar.app" "v=DMARC1;p=quarantine;rua=mailto:dmarc@innexar.app;ruf=mailto:dmarc@innexar.app;fo=1;adkim=r;aspf=r"
echo ""

echo "═══════════════════════════════════════════════════════════════"
echo "  ✅ CONFIGURAÇÃO CONCLUÍDA!"
echo "═══════════════════════════════════════════════════════════════"
echo ""
echo "📋 Registros adicionados:"
echo "  ✅ CNAME: em9640.innexar.app → u57693867.wl118.sendgrid.net"
echo "  ✅ CNAME: s1._domainkey.innexar.app → s1.domainkey.u57693867.wl118.sendgrid.net"
echo "  ✅ CNAME: s2._domainkey.innexar.app → s2.domainkey.u57693867.wl118.sendgrid.net"
echo "  ✅ TXT: _dmarc.innexar.app → v=DMARC1;p=quarantine;..."
echo ""
echo "⏱️  Aguarde alguns minutos para propagação DNS"
echo "🔍 Verifique em: https://dash.cloudflare.com → innexar.app → DNS"
echo ""

