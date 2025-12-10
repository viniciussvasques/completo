#!/bin/bash

echo "=== Configuração do Traefik com SSL Wildcard ==="
echo ""

# Verificar se .env existe
if [ ! -f .env ]; then
    echo "Criando arquivo .env a partir do exemplo..."
    cp .env.example .env
    echo ""
    echo "⚠️  IMPORTANTE: Edite o arquivo .env e configure:"
    echo "   - CF_API_EMAIL: Seu email do Cloudflare"
    echo "   - CF_API_KEY: Seu token ou Global API Key do Cloudflare"
    echo ""
    echo "Para obter as credenciais:"
    echo "   https://dash.cloudflare.com/profile/api-tokens"
    echo ""
    read -p "Pressione Enter após configurar o .env..."
fi

# Criar diretórios necessários
mkdir -p acme logs
chmod 600 acme/acme.json 2>/dev/null || touch acme/acme.json && chmod 600 acme/acme.json

# Verificar se as variáveis estão configuradas
source .env 2>/dev/null || true

if [ -z "$CF_API_EMAIL" ] || [ -z "$CF_API_KEY" ]; then
    echo "❌ Erro: CF_API_EMAIL e CF_API_KEY devem estar configurados no .env"
    exit 1
fi

echo "✅ Configuração verificada!"
echo ""
echo "Iniciando Traefik..."
docker compose up -d

echo ""
echo "Aguardando Traefik iniciar..."
sleep 5

echo ""
echo "Status:"
docker ps | grep traefik

echo ""
echo "Para ver os logs: docker logs traefik -f"
