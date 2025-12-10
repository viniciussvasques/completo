#!/bin/bash

# Script para configurar SPF, DKIM e DMARC corretamente
# Previne emails indo para spam

echo "🛡️  Configurando Proteção Anti-Spam (SPF, DKIM, DMARC)..."

# Obter token do Traefik
CF_DNS_API_TOKEN=$(docker exec traefik printenv CF_DNS_API_TOKEN 2>/dev/null | grep -v "^$" | head -1)

if [ -z "$CF_DNS_API_TOKEN" ]; then
    echo "❌ Erro: CF_DNS_API_TOKEN não encontrado no Traefik"
    exit 1
fi

echo "✅ Token do Cloudflare encontrado"

# Domínios
DOMAIN_MECANICA="mecanica365.com"
DOMAIN_INNEXAR="innexar.app"

# Chave DKIM do Mailcow (conforme painel)
DKIM_PUB_KEY="MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAuegUuWpBVJG6WO6lUXqfwg8rzEO6KVa4uMg4q2UEvTEgEaoL5SM6DH6HAGuiFYQyLeoHZrEwjMsUyXzsLM8yTI7Eqi4EHHJRmLjmU7rZtil5UufFJZjs7RpNp3tADgMwQF1i+OQvwOCitX6pIF6wyW7msSo3bgjsHUrr8AYEXahMVL9ay9IU/3SOSTVhGYZEdYrOp1Yob6MXTxjbxYYaFwspOcPKl4KbPSbNEVQj8DZEhQmm3KJpvxCXN3ODbnol+Ikvx39ixGtdY4oUFusW/YIGt/7yVzxILI8w6T21Pn+NcTL1CL+KGFS2zeBXQEZlHvRLApE9luZ9TtAIIXnf8wIDAQAB"
DKIM_SELECTOR="dkim"

# Função para obter Zone ID
get_zone_id() {
    local domain=$1
    curl -s -X GET "https://api.cloudflare.com/client/v4/zones?name=$domain" \
        -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
        -H "Content-Type: application/json" | \
        jq -r '.result[0].id'
}

# Função para criar/atualizar registro TXT
update_txt_record() {
    local zone_id=$1
    local name=$2
    local content=$3
    
    # Verificar se o registro já existe
    local record_id=$(curl -s -X GET "https://api.cloudflare.com/client/v4/zones/$zone_id/dns_records?type=TXT&name=$name" \
        -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
        -H "Content-Type: application/json" | \
        jq -r '.result[0].id')
    
    if [ "$record_id" != "null" ] && [ -n "$record_id" ]; then
        echo "  📝 Atualizando: $name"
        curl -s -X PATCH "https://api.cloudflare.com/client/v4/zones/$zone_id/dns_records/$record_id" \
            -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
            -H "Content-Type: application/json" \
            --data "{\"type\":\"TXT\",\"name\":\"$name\",\"content\":\"$content\",\"proxied\":false}" > /dev/null
    else
        echo "  ➕ Criando: $name"
        curl -s -X POST "https://api.cloudflare.com/client/v4/zones/$zone_id/dns_records" \
            -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
            -H "Content-Type: application/json" \
            --data "{\"type\":\"TXT\",\"name\":\"$name\",\"content\":\"$content\",\"proxied\":false}" > /dev/null
    fi
}

# Configurar mecanica365.com
echo ""
echo "🌐 Configurando $DOMAIN_MECANICA..."
ZONE_ID_MECANICA=$(get_zone_id $DOMAIN_MECANICA)

if [ -z "$ZONE_ID_MECANICA" ] || [ "$ZONE_ID_MECANICA" == "null" ]; then
    echo "❌ Erro: Domínio $DOMAIN_MECANICA não encontrado no Cloudflare"
    exit 1
fi

echo "✅ Zone ID: $ZONE_ID_MECANICA"

# 1. SPF - Sender Policy Framework
echo ""
echo "📧 1. Configurando SPF..."
SPF_CONTENT="v=spf1 mx a:mail.innexar.app ip4:38.100.203.70 ip6:2607:a540:400:3053::1 ~all"
update_txt_record "$ZONE_ID_MECANICA" "@" "$SPF_CONTENT"
echo "   ✅ SPF: $SPF_CONTENT"
echo "   ℹ️  ~all = soft fail (emails suspeitos são marcados, mas não rejeitados)"
echo "   💡 Para ser mais rigoroso, use -all (rejeita completamente)"

# 2. DKIM - DomainKeys Identified Mail
echo ""
echo "🔐 2. Configurando DKIM..."
DKIM_TXT="v=DKIM1;k=rsa;t=s;s=email;p=$DKIM_PUB_KEY"
update_txt_record "$ZONE_ID_MECANICA" "${DKIM_SELECTOR}._domainkey" "$DKIM_TXT"
echo "   ✅ DKIM: ${DKIM_SELECTOR}._domainkey.mecanica365.com"
echo "   ℹ️  Chave pública configurada (${#DKIM_PUB_KEY} caracteres)"

# 3. DMARC - Domain-based Message Authentication
echo ""
echo "🛡️  3. Configurando DMARC..."
# Política recomendada: quarantine (começa suave) ou reject (mais rigoroso)
# Para começar, usamos quarantine para não perder emails legítimos
DMARC_CONTENT="v=DMARC1;p=quarantine;rua=mailto:dmarc@mecanica365.com;ruf=mailto:dmarc@mecanica365.com;fo=1;adkim=r;aspf=r"
update_txt_record "$ZONE_ID_MECANICA" "_dmarc" "$DMARC_CONTENT"
echo "   ✅ DMARC: _dmarc.mecanica365.com"
echo "   ℹ️  p=quarantine = emails que falham vão para spam (não são rejeitados)"
echo "   ℹ️  rua = relatórios agregados enviados para dmarc@mecanica365.com"
echo "   ℹ️  ruf = relatórios de falhas enviados para dmarc@mecanica365.com"
echo "   💡 Após verificar que tudo funciona, pode mudar para p=reject"

# Configurar innexar.app também
echo ""
echo "🌐 Configurando $DOMAIN_INNEXAR..."
ZONE_ID_INNEXAR=$(get_zone_id $DOMAIN_INNEXAR)

if [ -n "$ZONE_ID_INNEXAR" ] && [ "$ZONE_ID_INNEXAR" != "null" ]; then
    echo "✅ Zone ID: $ZONE_ID_INNEXAR"
    
    # SPF para innexar.app
    echo ""
    echo "📧 Configurando SPF para innexar.app..."
    SPF_CONTENT_INNEXAR="v=spf1 mx a:mail.innexar.app ip4:38.100.203.70 ip6:2607:a540:400:3053::1 ~all"
    update_txt_record "$ZONE_ID_INNEXAR" "@" "$SPF_CONTENT_INNEXAR"
    echo "   ✅ SPF configurado para innexar.app"
    
    # DMARC para innexar.app
    echo ""
    echo "🛡️  Configurando DMARC para innexar.app..."
    DMARC_CONTENT_INNEXAR="v=DMARC1;p=quarantine;rua=mailto:dmarc@innexar.app;ruf=mailto:dmarc@innexar.app;fo=1;adkim=r;aspf=r"
    update_txt_record "$ZONE_ID_INNEXAR" "_dmarc" "$DMARC_CONTENT_INNEXAR"
    echo "   ✅ DMARC configurado para innexar.app"
fi

echo ""
echo "✅ Configuração Anti-Spam concluída!"
echo ""
echo "📋 Resumo:"
echo "   ✅ SPF configurado (define servidores autorizados)"
echo "   ✅ DKIM configurado (assinatura digital dos emails)"
echo "   ✅ DMARC configurado (política de autenticação)"
echo ""
echo "⏳ Aguarde 5-15 minutos para propagação DNS"
echo ""
echo "🔍 Verificar configuração:"
echo "   dig TXT mecanica365.com +short | grep spf"
echo "   dig TXT dkim._domainkey.mecanica365.com +short"
echo "   dig TXT _dmarc.mecanica365.com +short"
echo ""
echo "📧 Testar envio de email:"
echo "   1. Envie um email de teste para Gmail"
echo "   2. Verifique se não vai para spam"
echo "   3. Veja os headers do email (Mostrar original) para verificar SPF, DKIM, DMARC"
echo ""
echo "💡 Dica: Após alguns dias verificando que tudo funciona,"
echo "   você pode mudar DMARC de p=quarantine para p=reject"
echo "   (mais rigoroso, rejeita emails que falham autenticação)"

