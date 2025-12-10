#!/bin/bash

# Script para configurar DNS no Cloudflare usando API
# Requer: CF_API_KEY e CF_DNS_API_TOKEN configurados no Traefik

echo "🔧 Configurando DNS no Cloudflare..."

# Obter token do Traefik
CF_DNS_API_TOKEN=$(docker exec traefik printenv CF_DNS_API_TOKEN 2>/dev/null | grep -v "^$" | head -1)

if [ -z "$CF_DNS_API_TOKEN" ]; then
    echo "❌ Erro: CF_DNS_API_TOKEN não encontrado no Traefik"
    echo "Configure no docker-compose.yml do Traefik"
    exit 1
fi

echo "✅ Token do Cloudflare encontrado"

# IP do servidor
SERVER_IP="38.100.203.70"
SERVER_IPV6="2607:a540:0400:3053:0000:0000:0000:0001"

# Domínios
DOMAIN_INNEXAR="innexar.app"
DOMAIN_MECANICA="mecanica365.com"

echo ""
echo "📋 Configurações a serem aplicadas:"
echo "  - mail.innexar.app → $SERVER_IP (sem proxy)"
echo "  - autodiscover.innexar.app → $SERVER_IP (sem proxy)"
echo "  - autoconfig.innexar.app → $SERVER_IP (sem proxy)"
echo "  - autodiscover.mecanica365.com → mail.innexar.app (sem proxy)"
echo "  - autoconfig.mecanica365.com → mail.innexar.app (sem proxy)"
echo ""

# Função para obter Zone ID
get_zone_id() {
    local domain=$1
    curl -s -X GET "https://api.cloudflare.com/client/v4/zones?name=$domain" \
        -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
        -H "Content-Type: application/json" | \
        jq -r '.result[0].id'
}

# Função para criar/atualizar registro DNS
update_dns_record() {
    local zone_id=$1
    local type=$2
    local name=$3
    local content=$4
    local proxy=$5
    
    # Verificar se o registro já existe
    local record_id=$(curl -s -X GET "https://api.cloudflare.com/client/v4/zones/$zone_id/dns_records?type=$type&name=$name" \
        -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
        -H "Content-Type: application/json" | \
        jq -r '.result[0].id')
    
    if [ "$record_id" != "null" ] && [ -n "$record_id" ]; then
        echo "  📝 Atualizando registro existente: $name"
        curl -s -X PATCH "https://api.cloudflare.com/client/v4/zones/$zone_id/dns_records/$record_id" \
            -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
            -H "Content-Type: application/json" \
            --data "{\"type\":\"$type\",\"name\":\"$name\",\"content\":\"$content\",\"proxied\":$proxy}" > /dev/null
    else
        echo "  ➕ Criando novo registro: $name"
        curl -s -X POST "https://api.cloudflare.com/client/v4/zones/$zone_id/dns_records" \
            -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
            -H "Content-Type: application/json" \
            --data "{\"type\":\"$type\",\"name\":\"$name\",\"content\":\"$content\",\"proxied\":$proxy}" > /dev/null
    fi
}

# Configurar innexar.app
echo "🌐 Configurando $DOMAIN_INNEXAR..."
ZONE_ID_INNEXAR=$(get_zone_id $DOMAIN_INNEXAR)

if [ -z "$ZONE_ID_INNEXAR" ] || [ "$ZONE_ID_INNEXAR" == "null" ]; then
    echo "❌ Erro: Domínio $DOMAIN_INNEXAR não encontrado no Cloudflare"
else
    echo "✅ Zone ID: $ZONE_ID_INNEXAR"
    
    # mail.innexar.app - A record (sem proxy)
    update_dns_record "$ZONE_ID_INNEXAR" "A" "mail" "$SERVER_IP" "false"
    
    # mail.innexar.app - AAAA record (sem proxy)
    update_dns_record "$ZONE_ID_INNEXAR" "AAAA" "mail" "$SERVER_IPV6" "false"
    
    # autodiscover.innexar.app - A record (sem proxy)
    update_dns_record "$ZONE_ID_INNEXAR" "A" "autodiscover" "$SERVER_IP" "false"
    
    # autoconfig.innexar.app - A record (sem proxy)
    update_dns_record "$ZONE_ID_INNEXAR" "A" "autoconfig" "$SERVER_IP" "false"
    
    echo "✅ $DOMAIN_INNEXAR configurado!"
fi

# Configurar mecanica365.com
echo ""
echo "🌐 Configurando $DOMAIN_MECANICA..."
ZONE_ID_MECANICA=$(get_zone_id $DOMAIN_MECANICA)

if [ -z "$ZONE_ID_MECANICA" ] || [ "$ZONE_ID_MECANICA" == "null" ]; then
    echo "⚠️  Domínio $DOMAIN_MECANICA não encontrado no Cloudflare"
    echo "   (Pode estar no Dynadot - configure manualmente)"
else
    echo "✅ Zone ID: $ZONE_ID_MECANICA"
    
    # autodiscover.mecanica365.com - CNAME (sem proxy)
    update_dns_record "$ZONE_ID_MECANICA" "CNAME" "autodiscover" "mail.innexar.app" "false"
    
    # autoconfig.mecanica365.com - CNAME (sem proxy)
    update_dns_record "$ZONE_ID_MECANICA" "CNAME" "autoconfig" "mail.innexar.app" "false"
    
    # MX record (Cloudflare requer priority no content)
    MX_CONTENT="10 mail.innexar.app"
    MX_RECORD_ID=$(curl -s -X GET "https://api.cloudflare.com/client/v4/zones/$ZONE_ID_MECANICA/dns_records?type=MX&name=@&name=mecanica365.com" \
        -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
        -H "Content-Type: application/json" | \
        jq -r '.result[0].id')
    
    if [ "$MX_RECORD_ID" != "null" ] && [ -n "$MX_RECORD_ID" ]; then
        echo "  📝 Atualizando MX record existente"
        curl -s -X PATCH "https://api.cloudflare.com/client/v4/zones/$ZONE_ID_MECANICA/dns_records/$MX_RECORD_ID" \
            -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
            -H "Content-Type: application/json" \
            --data "{\"type\":\"MX\",\"name\":\"@\",\"content\":\"mail.innexar.app\",\"priority\":10}" > /dev/null
    else
        echo "  ➕ Criando novo MX record"
        curl -s -X POST "https://api.cloudflare.com/client/v4/zones/$ZONE_ID_MECANICA/dns_records" \
            -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
            -H "Content-Type: application/json" \
            --data "{\"type\":\"MX\",\"name\":\"@\",\"content\":\"mail.innexar.app\",\"priority\":10}" > /dev/null
    fi
    
    # SPF
    update_dns_record "$ZONE_ID_MECANICA" "TXT" "@" "v=spf1 mx a:mail.innexar.app ~all" "false"
    
    # SRV autodiscover
    # Nota: Cloudflare API pode não suportar SRV diretamente
    echo "  ⚠️  SRV record precisa ser configurado manualmente"
    
    echo "✅ $DOMAIN_MECANICA configurado!"
fi

echo ""
echo "✅ Configuração concluída!"
echo ""
echo "⏳ Aguarde alguns minutos para propagação DNS"
echo "🔍 Verifique com: dig A mail.innexar.app"

