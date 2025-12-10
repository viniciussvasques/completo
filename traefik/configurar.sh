#!/bin/bash

echo "=========================================="
echo "  Configuração do Traefik - SSL Wildcard"
echo "=========================================="
echo ""

# Verificar se .env existe
if [ ! -f .env ]; then
    echo "📝 Criando arquivo .env..."
    cp .env.example .env
    echo "✅ Arquivo .env criado!"
    echo ""
fi

echo "📋 Instruções para obter o token do Cloudflare:"
echo ""
echo "1. Acesse: https://dash.cloudflare.com/profile/api-tokens"
echo "2. Clique em 'Create Token'"
echo "3. Use o template 'Edit zone DNS' OU crie um token customizado:"
echo "   - Permissões: Zone → DNS → Edit"
echo "   - Zone: innexar.app"
echo "4. Copie o token (será mostrado apenas uma vez!)"
echo ""
echo "📖 Para instruções detalhadas, veja: GUIA_TOKEN_CLOUDFLARE.md"
echo ""

read -p "Você já tem o token? (s/n): " tem_token

if [ "$tem_token" != "s" ] && [ "$tem_token" != "S" ]; then
    echo ""
    echo "⚠️  Obtenha o token primeiro e depois execute este script novamente."
    echo "   Ou edite manualmente: nano .env"
    exit 0
fi

echo ""
echo "Escolha o método:"
echo "1. Token DNS (Recomendado - CF_DNS_API_TOKEN)"
echo "2. Global API Key (CF_API_EMAIL + CF_API_KEY)"
read -p "Opção (1 ou 2): " metodo

if [ "$metodo" = "1" ]; then
    echo ""
    read -p "Cole o CF_DNS_API_TOKEN aqui: " token
    if [ -z "$token" ]; then
        echo "❌ Token não pode estar vazio!"
        exit 1
    fi
    
    # Atualizar .env
    if grep -q "CF_DNS_API_TOKEN" .env; then
        sed -i "s|CF_DNS_API_TOKEN=.*|CF_DNS_API_TOKEN=$token|" .env
    else
        echo "CF_DNS_API_TOKEN=$token" >> .env
    fi
    
    echo "✅ Token DNS configurado!"
    
elif [ "$metodo" = "2" ]; then
    echo ""
    read -p "Email do Cloudflare: " email
    read -p "Global API Key: " api_key
    
    if [ -z "$email" ] || [ -z "$api_key" ]; then
        echo "❌ Email e API Key são obrigatórios!"
        exit 1
    fi
    
    # Atualizar .env
    if grep -q "CF_API_EMAIL" .env; then
        sed -i "s|CF_API_EMAIL=.*|CF_API_EMAIL=$email|" .env
    else
        echo "CF_API_EMAIL=$email" >> .env
    fi
    
    if grep -q "CF_API_KEY" .env; then
        sed -i "s|CF_API_KEY=.*|CF_API_KEY=$api_key|" .env
    else
        echo "CF_API_KEY=$api_key" >> .env
    fi
    
    echo "✅ Global API Key configurada!"
else
    echo "❌ Opção inválida!"
    exit 1
fi

# Proteger arquivo .env
chmod 600 .env

echo ""
echo "✅ Configuração concluída!"
echo ""
echo "Próximos passos:"
echo "1. Iniciar Traefik: docker compose up -d"
echo "2. Ver logs: docker logs traefik -f"
echo "3. Aguardar alguns minutos para gerar o certificado"
echo ""
