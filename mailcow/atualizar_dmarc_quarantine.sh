#!/bin/bash

# Script para atualizar DMARC de p=none para p=quarantine
# Isso ajuda a prevenir emails indo para spam

echo "🛡️  Atualizando DMARC para política mais rigorosa..."

# Obter token do Traefik
CF_DNS_API_TOKEN=$(docker exec traefik printenv CF_DNS_API_TOKEN 2>/dev/null | grep -v "^$" | head -1)

if [ -z "$CF_DNS_API_TOKEN" ]; then
    echo "❌ Erro: CF_DNS_API_TOKEN não encontrado"
    exit 1
fi

# Função para atualizar DMARC
update_dmarc() {
    local domain=$1
    local zone_id=$2
    
    echo ""
    echo "🌐 Atualizando DMARC para $domain..."
    
    # Buscar registro DMARC existente
    local record_id=$(curl -s -X GET "https://api.cloudflare.com/client/v4/zones/$zone_id/dns_records?type=TXT&name=_dmarc" \
        -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
        -H "Content-Type: application/json" | \
        jq -r '.result[0].id')
    
    if [ "$record_id" == "null" ] || [ -z "$record_id" ]; then
        echo "  ➕ Criando novo registro DMARC"
        curl -s -X POST "https://api.cloudflare.com/client/v4/zones/$zone_id/dns_records" \
            -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
            -H "Content-Type: application/json" \
            --data '{"type":"TXT","name":"_dmarc","content":"v=DMARC1;p=quarantine;rua=mailto:dmarc@'$domain';ruf=mailto:dmarc@'$domain';fo=1;adkim=r;aspf=r","proxied":false}' > /dev/null
    else
        echo "  📝 Atualizando registro DMARC existente"
        local result=$(curl -s -X PATCH "https://api.cloudflare.com/client/v4/zones/$zone_id/dns_records/$record_id" \
            -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
            -H "Content-Type: application/json" \
            --data '{"type":"TXT","name":"_dmarc","content":"v=DMARC1;p=quarantine;rua=mailto:dmarc@'$domain';ruf=mailto:dmarc@'$domain';fo=1;adkim=r;aspf=r","proxied":false}')
        
        if echo "$result" | jq -e '.success == true' > /dev/null 2>&1; then
            echo "  ✅ DMARC atualizado com sucesso!"
        else
            echo "  ❌ Erro ao atualizar DMARC"
            echo "$result" | jq -r '.errors[0].message' 2>/dev/null || echo "$result"
        fi
    fi
}

# Obter Zone IDs
echo "🔍 Obtendo Zone IDs..."

ZONE_ID_MECANICA=$(curl -s -X GET "https://api.cloudflare.com/client/v4/zones?name=mecanica365.com" \
    -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
    -H "Content-Type: application/json" | \
    jq -r '.result[0].id')

ZONE_ID_INNEXAR=$(curl -s -X GET "https://api.cloudflare.com/client/v4/zones?name=innexar.app" \
    -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
    -H "Content-Type: application/json" | \
    jq -r '.result[0].id')

# Atualizar DMARC
if [ -n "$ZONE_ID_MECANICA" ] && [ "$ZONE_ID_MECANICA" != "null" ]; then
    update_dmarc "mecanica365.com" "$ZONE_ID_MECANICA"
fi

if [ -n "$ZONE_ID_INNEXAR" ] && [ "$ZONE_ID_INNEXAR" != "null" ]; then
    update_dmarc "innexar.app" "$ZONE_ID_INNEXAR"
fi

echo ""
echo "✅ Atualização concluída!"
echo ""
echo "📋 Mudança aplicada:"
echo "   Antes: p=none (apenas monitora)"
echo "   Agora:  p=quarantine (emails que falham vão para spam)"
echo ""
echo "⏳ Aguarde 5-10 minutos para propagação DNS"
echo "🔍 Verifique com: dig TXT _dmarc.mecanica365.com +short"
echo ""
echo "💡 Após alguns dias verificando que tudo funciona,"
echo "   você pode mudar para p=reject (mais rigoroso)"

