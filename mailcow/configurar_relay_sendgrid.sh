#!/bin/bash

# Script para configurar SendGrid como relay SMTP no Mailcow
# Uso: ./configurar_relay_sendgrid.sh

echo "═══════════════════════════════════════════════════════════════"
echo "  CONFIGURAR RELAY SMTP - SENDGRID"
echo "═══════════════════════════════════════════════════════════════"
echo ""

# Verificar se está no diretório correto
if [ ! -f "mailcow.conf" ]; then
    echo "❌ Erro: Execute este script no diretório /projetos/mailcow"
    exit 1
fi

# Solicitar API Key do SendGrid
echo "📧 Configuração do SendGrid"
echo ""
echo "1. Acesse: https://signup.sendgrid.com/ (crie conta se necessário)"
echo "2. Vá em Settings → API Keys → Create API Key"
echo "3. Escolha 'Full Access' ou 'Restricted Access' (com Mail Send)"
echo "4. Copie a chave (começa com SG.)"
echo ""
read -p "Cole sua API Key do SendGrid: " SENDGRID_API_KEY

if [ -z "$SENDGRID_API_KEY" ]; then
    echo "❌ Erro: API Key não pode estar vazia"
    exit 1
fi

# Verificar se a API Key tem formato correto
if [[ ! "$SENDGRID_API_KEY" =~ ^SG\. ]]; then
    echo "⚠️  Aviso: A API Key do SendGrid geralmente começa com 'SG.'"
    read -p "Deseja continuar mesmo assim? (s/N): " CONTINUE
    if [[ ! "$CONTINUE" =~ ^[Ss]$ ]]; then
        exit 1
    fi
fi

echo ""
echo "🔧 Configurando relay no Mailcow..."
echo ""

# Verificar se há API Key do Mailcow configurada
if grep -q "^API_KEY=" mailcow.conf 2>/dev/null; then
    MAILCOW_API_KEY=$(grep "^API_KEY=" mailcow.conf | cut -d'=' -f2)
    API_ALLOW_FROM=$(grep "^API_ALLOW_FROM=" mailcow.conf | cut -d'=' -f2)
    
    if [ -n "$MAILCOW_API_KEY" ] && [ -n "$API_ALLOW_FROM" ]; then
        echo "✅ API Key do Mailcow encontrada"
        echo ""
        echo "Configurando via API..."
        
        RESPONSE=$(curl -s -w "\n%{http_code}" -X POST "https://mail.innexar.app/api/v1/add/relayhost" \
          -H "X-API-Key: ${MAILCOW_API_KEY}" \
          -H "Content-Type: application/json" \
          -d "{
            \"hostname\": \"smtp.sendgrid.net:587\",
            \"username\": \"apikey\",
            \"password\": \"${SENDGRID_API_KEY}\"
          }")
        
        HTTP_CODE=$(echo "$RESPONSE" | tail -n1)
        BODY=$(echo "$RESPONSE" | sed '$d')
        
        if [ "$HTTP_CODE" = "200" ] || [ "$HTTP_CODE" = "201" ]; then
            echo "✅ Relay configurado com sucesso via API!"
            echo ""
            echo "📋 Próximos passos:"
            echo "1. Acesse: https://mail.innexar.app"
            echo "2. Vá em Configuration → Mail Setup → Domains"
            echo "3. Edite o domínio 'innexar.app'"
            echo "4. Selecione o relay 'smtp.sendgrid.net:587' no campo 'Relay Transport'"
            echo "5. Salve as alterações"
            echo ""
            echo "6. Atualize o SPF no Cloudflare:"
            echo "   Adicione 'include:sendgrid.net' ao registro SPF"
            echo "   Exemplo: v=spf1 mx a:mail.innexar.app include:sendgrid.net ~all"
        else
            echo "⚠️  Erro ao configurar via API (código: $HTTP_CODE)"
            echo "Resposta: $BODY"
            echo ""
            echo "📋 Configure manualmente:"
            echo "1. Acesse: https://mail.innexar.app"
            echo "2. Vá em Configuration → Routing"
            echo "3. Adicione relay:"
            echo "   Host: smtp.sendgrid.net:587"
            echo "   Username: apikey"
            echo "   Password: ${SENDGRID_API_KEY}"
        fi
    else
        echo "⚠️  API Key do Mailcow não configurada completamente"
        echo ""
        echo "📋 Configure manualmente:"
        echo "1. Acesse: https://mail.innexar.app"
        echo "2. Vá em Configuration → Routing"
        echo "3. Adicione relay:"
        echo "   Host: smtp.sendgrid.net:587"
        echo "   Username: apikey"
        echo "   Password: ${SENDGRID_API_KEY}"
    fi
else
    echo "⚠️  API Key do Mailcow não encontrada"
    echo ""
    echo "📋 Configure manualmente:"
    echo "1. Acesse: https://mail.innexar.app"
    echo "2. Vá em Configuration → Routing"
    echo "3. Adicione relay:"
    echo "   Host: smtp.sendgrid.net:587"
    echo "   Username: apikey"
    echo "   Password: ${SENDGRID_API_KEY}"
fi

echo ""
echo "═══════════════════════════════════════════════════════════════"
echo "  IMPORTANTE: Atualizar SPF no Cloudflare"
echo "═══════════════════════════════════════════════════════════════"
echo ""
echo "Adicione 'include:sendgrid.net' ao registro SPF:"
echo ""
echo "Registro TXT para innexar.app:"
echo "v=spf1 mx a:mail.innexar.app include:sendgrid.net ~all"
echo ""
echo "═══════════════════════════════════════════════════════════════"

