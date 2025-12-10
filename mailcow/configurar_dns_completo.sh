#!/bin/bash

# Script completo para configurar TODOS os registros DNS no Cloudflare
# Inclui registros obrigatórios e opcionais

echo "🔧 Configurando DNS COMPLETO no Cloudflare..."

# Obter token do Traefik
CF_DNS_API_TOKEN=$(docker exec traefik printenv CF_DNS_API_TOKEN 2>/dev/null | grep -v "^$" | head -1)

if [ -z "$CF_DNS_API_TOKEN" ]; then
    echo "❌ Erro: CF_DNS_API_TOKEN não encontrado no Traefik"
    exit 1
fi

echo "✅ Token do Cloudflare encontrado"

# IP do servidor
SERVER_IP="38.100.203.70"
SERVER_IPV6="2607:a540:0400:3053:0000:0000:0000:0001"

# Domínios
DOMAIN_INNEXAR="innexar.app"
DOMAIN_MECANICA="mecanica365.com"

# Chave DKIM do painel do Mailcow (conforme mostrado pelo usuário)
echo ""
echo "🔑 Usando chave DKIM do painel do Mailcow..."
DKIM_PUB_KEY="MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAuegUuWpBVJG6WO6lUXqfwg8rzEO6KVa4uMg4q2UEvTEgEaoL5SM6DH6HAGuiFYQyLeoHZrEwjMsUyXzsLM8yTI7Eqi4EHHJRmLjmU7rZtil5UufFJZjs7RpNp3tADgMwQF1i+OQvwOCitX6pIF6wyW7msSo3bgjsHUrr8AYEXahMVL9ay9IU/3SOSTVhGYZEdYrOp1Yob6MXTxjbxYYaFwspOcPKl4KbPSbNEVQj8DZEhQmm3KJpvxCXN3ODbnol+Ikvx39ixGtdY4oUFusW/YIGt/7yVzxILI8w6T21Pn+NcTL1CL+KGFS2zeBXQEZlHvRLApE9luZ9TtAIIXnf8wIDAQAB"
DKIM_SELECTOR="dkim"

echo "✅ DKIM Selector: $DKIM_SELECTOR"
echo "✅ DKIM Key obtida (${#DKIM_PUB_KEY} caracteres)"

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
    local priority=${6:-""}
    
    # Verificar se o registro já existe
    local record_id=$(curl -s -X GET "https://api.cloudflare.com/client/v4/zones/$zone_id/dns_records?type=$type&name=$name" \
        -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
        -H "Content-Type: application/json" | \
        jq -r '.result[0].id')
    
    local data_json
    if [ "$type" == "MX" ]; then
        data_json="{\"type\":\"$type\",\"name\":\"$name\",\"content\":\"$content\",\"priority\":${priority:-10},\"proxied\":$proxy}"
    elif [ "$type" == "SRV" ]; then
        data_json="{\"type\":\"$type\",\"name\":\"$name\",\"data\":$content,\"proxied\":$proxy}"
    else
        data_json="{\"type\":\"$type\",\"name\":\"$name\",\"content\":\"$content\",\"proxied\":$proxy}"
    fi
    
    if [ "$record_id" != "null" ] && [ -n "$record_id" ]; then
        echo "  📝 Atualizando: $name ($type)"
        curl -s -X PATCH "https://api.cloudflare.com/client/v4/zones/$zone_id/dns_records/$record_id" \
            -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
            -H "Content-Type: application/json" \
            --data "$data_json" > /dev/null
    else
        echo "  ➕ Criando: $name ($type)"
        curl -s -X POST "https://api.cloudflare.com/client/v4/zones/$zone_id/dns_records" \
            -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
            -H "Content-Type: application/json" \
            --data "$data_json" > /dev/null
    fi
}

# Configurar innexar.app
echo ""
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
    
    # TLSA record (opcional)
    TLSA_CONTENT="3 1 1 6a07b16327e92200b98a7348974530ffdea1ab98d616355665d4cf5ad049a3b4"
    update_dns_record "$ZONE_ID_INNEXAR" "TLSA" "_25._tcp.mail" "$TLSA_CONTENT" "false"
    
    echo "✅ $DOMAIN_INNEXAR configurado!"
fi

# Configurar mecanica365.com
echo ""
echo "🌐 Configurando $DOMAIN_MECANICA..."
ZONE_ID_MECANICA=$(get_zone_id $DOMAIN_MECANICA)

if [ -z "$ZONE_ID_MECANICA" ] || [ "$ZONE_ID_MECANICA" == "null" ]; then
    echo "❌ Erro: Domínio $DOMAIN_MECANICA não encontrado no Cloudflare"
else
    echo "✅ Zone ID: $ZONE_ID_MECANICA"
    
    # autodiscover.mecanica365.com - CNAME (sem proxy)
    update_dns_record "$ZONE_ID_MECANICA" "CNAME" "autodiscover" "mail.innexar.app" "false"
    
    # autoconfig.mecanica365.com - CNAME (sem proxy)
    update_dns_record "$ZONE_ID_MECANICA" "CNAME" "autoconfig" "mail.innexar.app" "false"
    
    # MX record
    MX_RECORD_ID=$(curl -s -X GET "https://api.cloudflare.com/client/v4/zones/$ZONE_ID_MECANICA/dns_records?type=MX&name=@&name=mecanica365.com" \
        -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
        -H "Content-Type: application/json" | \
        jq -r '.result[0].id')
    
    if [ "$MX_RECORD_ID" != "null" ] && [ -n "$MX_RECORD_ID" ]; then
        echo "  📝 Atualizando MX record"
        curl -s -X PATCH "https://api.cloudflare.com/client/v4/zones/$ZONE_ID_MECANICA/dns_records/$MX_RECORD_ID" \
            -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
            -H "Content-Type: application/json" \
            --data "{\"type\":\"MX\",\"name\":\"@\",\"content\":\"mail.innexar.app\",\"priority\":10,\"proxied\":false}" > /dev/null
    else
        echo "  ➕ Criando MX record"
        curl -s -X POST "https://api.cloudflare.com/client/v4/zones/$ZONE_ID_MECANICA/dns_records" \
            -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
            -H "Content-Type: application/json" \
            --data "{\"type\":\"MX\",\"name\":\"@\",\"content\":\"mail.innexar.app\",\"priority\":10,\"proxied\":false}" > /dev/null
    fi
    
    # SPF
    update_dns_record "$ZONE_ID_MECANICA" "TXT" "@" "v=spf1 mx a:mail.innexar.app ~all" "false"
    
    # DKIM
    DKIM_TXT="v=DKIM1;k=rsa;t=s;s=email;p=$DKIM_PUB_KEY"
    update_dns_record "$ZONE_ID_MECANICA" "TXT" "${DKIM_SELECTOR}._domainkey" "$DKIM_TXT" "false"
    
    # Verificar se o registro TXT SPF já existe e não sobrescrever
    SPF_RECORD_ID=$(curl -s -X GET "https://api.cloudflare.com/client/v4/zones/$ZONE_ID_MECANICA/dns_records?type=TXT&name=@&name=mecanica365.com" \
        -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
        -H "Content-Type: application/json" | \
        jq -r '.result[] | select(.content | contains("spf1")) | .id' | head -1)
    
    if [ -z "$SPF_RECORD_ID" ] || [ "$SPF_RECORD_ID" == "null" ]; then
        echo "  ➕ Criando SPF record"
        curl -s -X POST "https://api.cloudflare.com/client/v4/zones/$ZONE_ID_MECANICA/dns_records" \
            -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
            -H "Content-Type: application/json" \
            --data "{\"type\":\"TXT\",\"name\":\"@\",\"content\":\"v=spf1 mx a:mail.innexar.app ~all\",\"proxied\":false}" > /dev/null
    fi
    
    # DMARC (opcional)
    DMARC_TXT="v=DMARC1;p=none;rua=mailto:dmarc@mecanica365.com"
    update_dns_record "$ZONE_ID_MECANICA" "TXT" "_dmarc" "$DMARC_TXT" "false"
    
    # SRV autodiscover (opcional)
    # Cloudflare não suporta SRV via API padrão, mas vamos tentar
    SRV_NAME="_autodiscover._tcp"
    SRV_RECORD_ID=$(curl -s -X GET "https://api.cloudflare.com/client/v4/zones/$ZONE_ID_MECANICA/dns_records?type=SRV&name=$SRV_NAME" \
        -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
        -H "Content-Type: application/json" | \
        jq -r '.result[0].id')
    
    if [ "$SRV_RECORD_ID" != "null" ] && [ -n "$SRV_RECORD_ID" ]; then
        echo "  📝 Atualizando SRV record"
        curl -s -X PATCH "https://api.cloudflare.com/client/v4/zones/$ZONE_ID_MECANICA/dns_records/$SRV_RECORD_ID" \
            -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
            -H "Content-Type: application/json" \
            --data "{\"type\":\"SRV\",\"name\":\"$SRV_NAME\",\"data\":{\"name\":\"mail.innexar.app\",\"port\":443,\"priority\":0,\"proto\":\"_tcp\",\"service\":\"_autodiscover\",\"target\":\"mail.innexar.app\",\"weight\":0},\"proxied\":false}" > /dev/null
    else
        echo "  ➕ Criando SRV record"
        curl -s -X POST "https://api.cloudflare.com/client/v4/zones/$ZONE_ID_MECANICA/dns_records" \
            -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
            -H "Content-Type: application/json" \
            --data "{\"type\":\"SRV\",\"name\":\"$SRV_NAME\",\"data\":{\"name\":\"mail.innexar.app\",\"port\":443,\"priority\":0,\"proto\":\"_tcp\",\"service\":\"_autodiscover\",\"target\":\"mail.innexar.app\",\"weight\":0},\"proxied\":false}" > /dev/null
    fi
    
    echo "✅ $DOMAIN_MECANICA configurado!"
fi

echo ""
echo "✅ Configuração COMPLETA concluída!"
echo ""
echo "⏳ Aguarde alguns minutos para propagação DNS"
echo "🔍 Verifique no painel do Mailcow após alguns minutos"

