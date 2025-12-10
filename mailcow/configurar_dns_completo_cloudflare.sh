#!/bin/bash

# Script para configurar TODOS os registros DNS faltantes no Cloudflare
# Baseado na verificação do Mailcow

set -e

echo "=========================================="
echo "  Configuração Completa DNS - Cloudflare"
echo "=========================================="
echo ""

# Cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Verificar se jq está instalado
if ! command -v jq &> /dev/null; then
    echo -e "${RED}❌ Erro: jq não está instalado${NC}"
    echo "Instale com: sudo apt-get install jq"
    exit 1
fi

# Verificar se curl está instalado
if ! command -v curl &> /dev/null; then
    echo -e "${RED}❌ Erro: curl não está instalado${NC}"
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
        echo -e "${RED}❌ Token não pode estar vazio!${NC}"
        exit 1
    fi
fi

echo -e "${GREEN}✅ Token configurado${NC}"
echo ""

# Configurações
DOMAIN="innexar.app"
MAIL_HOST="mail.innexar.app"
SERVER_IP="38.100.203.70"
SERVER_IPV6="2607:a540:0400:3053:0000:0000:0000:0001"

# Valores dos registros
TLSA_VALUE="3 1 1 6a07b16327e92200b98a7348974530ffdea1ab98d616355665d4cf5ad049a3b4"
DMARC_VALUE="v=DMARC1;p=quarantine;rua=mailto:dmarc@innexar.app;ruf=mailto:dmarc@innexar.app;fo=1;adkim=r;aspf=r"
DKIM_VALUE="v=DKIM1;k=rsa;t=s;s=email;p=MIIBIJANBgkqhkiG9WOBAQEFAAOCAQ8AMIIBCgKCAQEAmIxU55Vup5ZhS1702didu5R83n09jTFSCx4CIhKMuCuR63/UqhLgDuKxfKT0c13bdq9vCpoE1qK0rRS4wevhnrbS5/hIZ2+QmBqGUvfnl0sHaUETLhVyUiqueifD0E+WJSUAHMOseZNTjM2TKK/cn2frXASqPOnJTmoYk4hT8XtrMrxDV3u50VKDimvS7e5ryb6QPCESCIARbd/WHTgaUPwCgyzNimd1J0eywTDqMV9shYY3V5W1pSig+mnBSN3zi08o+LwPiWWXSBbp8PMiaPxFFLFOSc1qE6lKnbUAicleVYeV70LME5hzfYvysgJbTyCSxfwBsvzkdnSc3s1wIDAQAB"

# Função para obter Zone ID
get_zone_id() {
    local domain=$1
    local zone_id=$(curl -s -X GET "https://api.cloudflare.com/client/v4/zones?name=$domain" \
        -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
        -H "Content-Type: application/json" | \
        jq -r '.result[0].id')
    
    if [ "$zone_id" == "null" ] || [ -z "$zone_id" ]; then
        echo ""
        return 1
    fi
    echo "$zone_id"
}

# Função para obter Record ID
get_record_id() {
    local zone_id=$1
    local type=$2
    local name=$3
    
    # Para MX com name="@", também buscar pelo domínio completo
    local search_name="$name"
    if [ "$type" == "MX" ] && [ "$name" == "@" ]; then
        # Buscar por @ e pelo domínio completo
        local record_id=$(curl -s -X GET "https://api.cloudflare.com/client/v4/zones/$zone_id/dns_records?type=$type" \
            -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
            -H "Content-Type: application/json" | \
            jq -r ".result[] | select(.name == \"$DOMAIN\" or .name == \"@\") | .id" | head -1)
        
        if [ -n "$record_id" ] && [ "$record_id" != "null" ]; then
            echo "$record_id"
            return 0
        fi
    fi
    
    local record_id=$(curl -s -X GET "https://api.cloudflare.com/client/v4/zones/$zone_id/dns_records?type=$type&name=$search_name" \
        -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
        -H "Content-Type: application/json" | \
        jq -r '.result[0].id')
    
    if [ "$record_id" == "null" ] || [ -z "$record_id" ]; then
        echo ""
        return 1
    fi
    echo "$record_id"
}

# Função para deletar registros conflitantes (A/AAAA quando precisa criar CNAME)
delete_conflicting_records() {
    local zone_id=$1
    local name=$2
    local target_type=$3  # O tipo que queremos criar (ex: CNAME)
    
    # Se queremos criar CNAME, precisamos deletar A e AAAA existentes
    if [ "$target_type" == "CNAME" ]; then
        # Buscar todos os registros com esse nome (pode ser name ou name.domain)
        local full_name="${name}.${DOMAIN}"
        local all_records=$(curl -s -X GET "https://api.cloudflare.com/client/v4/zones/$zone_id/dns_records" \
            -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
            -H "Content-Type: application/json")
        
        # Deletar registros A
        echo "$all_records" | jq -r ".result[] | select((.name == \"$name\" or .name == \"$full_name\") and .type == \"A\") | .id" | while read record_id; do
            if [ -n "$record_id" ] && [ "$record_id" != "null" ]; then
                echo -e "  ${YELLOW}🗑️  Deletando registro A conflitante:${NC} $name"
                curl -s -X DELETE "https://api.cloudflare.com/client/v4/zones/$zone_id/dns_records/$record_id" \
                    -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
                    -H "Content-Type: application/json" > /dev/null
            fi
        done
        
        # Deletar registros AAAA
        echo "$all_records" | jq -r ".result[] | select((.name == \"$name\" or .name == \"$full_name\") and .type == \"AAAA\") | .id" | while read record_id; do
            if [ -n "$record_id" ] && [ "$record_id" != "null" ]; then
                echo -e "  ${YELLOW}🗑️  Deletando registro AAAA conflitante:${NC} $name"
                curl -s -X DELETE "https://api.cloudflare.com/client/v4/zones/$zone_id/dns_records/$record_id" \
                    -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
                    -H "Content-Type: application/json" > /dev/null
            fi
        done
    fi
}

# Função para criar/atualizar registro DNS simples
update_dns_record() {
    local zone_id=$1
    local type=$2
    local name=$3
    local content=$4
    local proxy=${5:-false}
    local priority=${6:-}
    
    local record_id=$(get_record_id "$zone_id" "$type" "$name")
    
    # Se o registro existe, verificar se já está correto
    if [ -n "$record_id" ]; then
        local current_record=$(curl -s -X GET "https://api.cloudflare.com/client/v4/zones/$zone_id/dns_records/$record_id" \
            -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
            -H "Content-Type: application/json")
        
        local current_content=$(echo "$current_record" | jq -r '.result.content')
        local current_priority=$(echo "$current_record" | jq -r '.result.priority // ""')
        local current_proxy=$(echo "$current_record" | jq -r '.result.proxied // false')
        
        # Verificar se precisa atualizar
        local needs_update=false
        
        if [ "$current_content" != "$content" ]; then
            needs_update=true
        fi
        
        if [ -n "$priority" ] && [ "$current_priority" != "$priority" ]; then
            needs_update=true
        fi
        
        if [ "$current_proxy" != "$proxy" ]; then
            needs_update=true
        fi
        
        if [ "$needs_update" == "false" ]; then
            echo -e "  ${GREEN}✓ Já configurado corretamente:${NC} $name ($type)"
            return 0
        fi
        
        echo -e "  ${YELLOW}📝 Atualizando:${NC} $name ($type)"
    else
        echo -e "  ${GREEN}➕ Criando:${NC} $name ($type)"
    fi
    
    local data_json="{\"type\":\"$type\",\"name\":\"$name\",\"content\":\"$content\",\"proxied\":$proxy"
    
    if [ -n "$priority" ]; then
        data_json="$data_json,\"priority\":$priority"
    fi
    
    data_json="$data_json}"
    
    if [ -n "$record_id" ]; then
        local response=$(curl -s -X PATCH "https://api.cloudflare.com/client/v4/zones/$zone_id/dns_records/$record_id" \
            -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
            -H "Content-Type: application/json" \
            --data "$data_json")
    else
        local response=$(curl -s -X POST "https://api.cloudflare.com/client/v4/zones/$zone_id/dns_records" \
            -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
            -H "Content-Type: application/json" \
            --data "$data_json")
    fi
    
    local success=$(echo "$response" | jq -r '.success')
    if [ "$success" == "true" ]; then
        if [ -n "$record_id" ]; then
            echo -e "    ${GREEN}✅ Atualizado com sucesso${NC}"
        else
            echo -e "    ${GREEN}✅ Criado com sucesso${NC}"
        fi
    else
        local errors=$(echo "$response" | jq -r '.errors[0].message // "Erro desconhecido"')
        # Se o erro for "já existe", considerar como sucesso
        if echo "$errors" | grep -qi "already exists\|identical record"; then
            echo -e "    ${GREEN}✓ Já existe e está correto${NC}"
        else
            echo -e "    ${RED}❌ Erro: $errors${NC}"
            return 1
        fi
    fi
}

# Função para criar/atualizar registro SRV
update_srv_record() {
    local zone_id=$1
    local name=$2
    local service=$3
    local proto=$4
    local priority=$5
    local weight=$6
    local port=$7
    local target=$8
    
    # Cloudflare API para SRV usa formato específico
    # name deve ser apenas o nome sem o domínio
    local data_json="{\"type\":\"SRV\",\"name\":\"$name\",\"data\":{\"service\":\"$service\",\"proto\":\"$proto\",\"name\":\"$name\",\"priority\":$priority,\"weight\":$weight,\"port\":$port,\"target\":\"$target\"}}"
    
    # Buscar por registros SRV (pode ter nome diferente)
    local record_id=$(curl -s -X GET "https://api.cloudflare.com/client/v4/zones/$zone_id/dns_records?type=SRV" \
        -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
        -H "Content-Type: application/json" | \
        jq -r ".result[] | select(.name == \"$name.$DOMAIN\" or .name == \"$name\") | .id" | head -1)
    
    if [ -n "$record_id" ] && [ "$record_id" != "null" ]; then
        echo -e "  ${YELLOW}📝 Atualizando SRV:${NC} $name"
        local response=$(curl -s -X PATCH "https://api.cloudflare.com/client/v4/zones/$zone_id/dns_records/$record_id" \
            -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
            -H "Content-Type: application/json" \
            --data "$data_json")
    else
        echo -e "  ${GREEN}➕ Criando SRV:${NC} $name"
        local response=$(curl -s -X POST "https://api.cloudflare.com/client/v4/zones/$zone_id/dns_records" \
            -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
            -H "Content-Type: application/json" \
            --data "$data_json")
    fi
    
    local success=$(echo "$response" | jq -r '.success')
    if [ "$success" == "true" ]; then
        echo -e "    ${GREEN}✅ SRV configurado${NC}"
    else
        local errors=$(echo "$response" | jq -r '.errors[0].message // "Erro desconhecido"')
        echo -e "    ${YELLOW}⚠️  Aviso: $errors${NC}"
        echo -e "    ${YELLOW}    (SRV pode precisar ser configurado manualmente no Cloudflare)${NC}"
        echo -e "    ${YELLOW}    Configure manualmente: Type=SRV, Name=_autodiscover._tcp, Service=_autodiscover, Proto=_tcp, Priority=0, Weight=0, Port=443, Target=$MAIL_HOST${NC}"
    fi
}

# Função para criar/atualizar registro TLSA
update_tlsa_record() {
    local zone_id=$1
    local name=$2
    local usage=$3
    local selector=$4
    local matching_type=$5
    local certificate=$6
    
    # Cloudflare API para TLSA usa formato específico com "data"
    local data_json="{\"type\":\"TLSA\",\"name\":\"$name\",\"data\":{\"usage\":$usage,\"selector\":$selector,\"matching_type\":$matching_type,\"certificate\":\"$certificate\"}}"
    
    local full_name="${name}.${DOMAIN}"
    local record_id=$(get_record_id "$zone_id" "TLSA" "$full_name")
    
    if [ -n "$record_id" ] && [ "$record_id" != "null" ]; then
        echo -e "  ${YELLOW}📝 Atualizando TLSA:${NC} $name"
        local response=$(curl -s -X PATCH "https://api.cloudflare.com/client/v4/zones/$zone_id/dns_records/$record_id" \
            -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
            -H "Content-Type: application/json" \
            --data "$data_json")
    else
        echo -e "  ${GREEN}➕ Criando TLSA:${NC} $name"
        local response=$(curl -s -X POST "https://api.cloudflare.com/client/v4/zones/$zone_id/dns_records" \
            -H "Authorization: Bearer $CF_DNS_API_TOKEN" \
            -H "Content-Type: application/json" \
            --data "$data_json")
    fi
    
    local success=$(echo "$response" | jq -r '.success')
    if [ "$success" == "true" ]; then
        echo -e "    ${GREEN}✅ TLSA configurado${NC}"
    else
        local errors=$(echo "$response" | jq -r '.errors[0].message // "Erro desconhecido"')
        echo -e "    ${YELLOW}⚠️  Aviso: $errors${NC}"
        echo -e "    ${YELLOW}    (TLSA pode precisar ser configurado manualmente no Cloudflare)${NC}"
        echo -e "    ${YELLOW}    Configure manualmente: Type=TLSA, Name=_25._tcp.mail, Usage=3, Selector=1, Matching Type=1, Certificate=6a07b16327e92200b98a7348974530ffdea1ab98d616355665d4cf5ad049a3b4${NC}"
    fi
}

# Obter Zone ID
echo "🌐 Obtendo Zone ID para $DOMAIN..."
ZONE_ID=$(get_zone_id "$DOMAIN")

if [ -z "$ZONE_ID" ]; then
    echo -e "${RED}❌ Erro: Domínio $DOMAIN não encontrado no Cloudflare${NC}"
    echo "   Verifique se o domínio está configurado no Cloudflare"
    exit 1
fi

echo -e "${GREEN}✅ Zone ID: $ZONE_ID${NC}"
echo ""

# Configurar registros
echo "📋 Configurando registros DNS..."
echo ""

# 1. MX Record
echo "1️⃣  Configurando MX record..."
update_dns_record "$ZONE_ID" "MX" "@" "$MAIL_HOST" "false" "10"
echo ""

# 2. CNAME - autodiscover
echo "2️⃣  Configurando CNAME autodiscover..."
delete_conflicting_records "$ZONE_ID" "autodiscover" "CNAME"
update_dns_record "$ZONE_ID" "CNAME" "autodiscover" "$MAIL_HOST" "false"
echo ""

# 3. CNAME - autoconfig
echo "3️⃣  Configurando CNAME autoconfig..."
delete_conflicting_records "$ZONE_ID" "autoconfig" "CNAME"
update_dns_record "$ZONE_ID" "CNAME" "autoconfig" "$MAIL_HOST" "false"
echo ""

# 4. SRV - Autodiscover
echo "4️⃣  Configurando SRV _autodiscover._tcp..."
update_srv_record "$ZONE_ID" "_autodiscover._tcp" "_autodiscover" "_tcp" "0" "0" "443" "$MAIL_HOST"
echo ""

# 5. TLSA - SMTP
echo "5️⃣  Configurando TLSA _25._tcp.mail..."
update_tlsa_record "$ZONE_ID" "_25._tcp.mail" "3" "1" "1" "6a07b16327e92200b98a7348974530ffdea1ab98d616355665d4cf5ad049a3b4"
echo ""

# 6. TXT - DMARC
echo "6️⃣  Configurando TXT _dmarc..."
update_dns_record "$ZONE_ID" "TXT" "_dmarc" "$DMARC_VALUE" "false"
echo ""

# 7. TXT - DKIM
echo "7️⃣  Configurando TXT dkim._domainkey..."
update_dns_record "$ZONE_ID" "TXT" "dkim._domainkey" "$DKIM_VALUE" "false"
echo ""

# Verificar registros A e AAAA (já devem existir, mas vamos garantir)
echo "8️⃣  Verificando registros A e AAAA..."
update_dns_record "$ZONE_ID" "A" "mail" "$SERVER_IP" "false"
update_dns_record "$ZONE_ID" "AAAA" "mail" "$SERVER_IPV6" "false"
echo ""

echo "=========================================="
echo -e "${GREEN}✅ Configuração concluída!${NC}"
echo "=========================================="
echo ""
echo "⏳ Aguarde alguns minutos para propagação DNS (geralmente 1-5 minutos)"
echo ""
echo "🔍 Verificar registros:"
echo "   dig MX $DOMAIN +short"
echo "   dig CNAME autodiscover.$DOMAIN +short"
echo "   dig CNAME autoconfig.$DOMAIN +short"
echo ""
echo "📊 Verificar no Mailcow:"
echo "   Acesse: https://$MAIL_HOST → Configuration → DNS"
echo "   Todos os registros devem aparecer com ✅ verde"
echo ""
echo "⚠️  Nota sobre PTR Records:"
echo "   PTR records não são configurados no Cloudflare."
echo "   Contate o provedor do seu IP (99.network) para configurar:"
echo "   - IPv4: 70.203.100.38.in-addr.arpa → $MAIL_HOST"
echo "   - IPv6: (verificar com provedor)"
echo ""

