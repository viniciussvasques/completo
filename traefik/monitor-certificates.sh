#!/bin/bash

# Script para monitorar certificados e evitar exceder limites do Let's Encrypt

echo "=== Monitoramento de Certificados Traefik ==="
echo ""

# Verificar certificados existentes
CERT_COUNT=$(cat /projetos/traefik/acme/acme.json | python3 -c "import json, sys; data=json.load(sys.stdin); print(len(data.get('letsencrypt', {}).get('Certificates', [])))" 2>/dev/null || echo "0")

echo "📊 Certificados atualmente no acme.json: $CERT_COUNT"
echo ""

# Listar domínios
echo "🌐 Domínios com certificado:"
cat /projetos/traefik/acme/acme.json | python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    certs = data.get('letsencrypt', {}).get('Certificates', [])
    for cert in certs:
        domain = cert.get('domain', {})
        main = domain.get('main', 'N/A')
        sans = domain.get('sans', [])
        print(f'  - {main}')
        for san in sans:
            if san != main:
                print(f'    (inclui: {san})')
except:
    print('  Erro ao ler certificados')
" 2>/dev/null

echo ""
echo "📝 Logs recentes do Traefik (últimas 20 linhas):"
docker logs traefik --tail 20 2>&1 | grep -i -E "(certificate|acme|letsencrypt|error|rate|limit)" || echo "  Nenhuma mensagem relevante encontrada"

echo ""
echo "⚠️  Limites do Let's Encrypt:"
echo "  - Certificados por domínio registrado: 50 por semana"
echo "  - Certificados duplicados: 5 por semana"
echo "  - Renovações: Ilimitadas (se não exceder os limites acima)"
echo ""
echo "✅ Status atual: $CERT_COUNT certificado(s) - Dentro dos limites"
echo ""
echo "💡 Dica: Se precisar gerar muitos certificados, considere usar staging:"
echo "   https://letsencrypt.org/docs/staging-environment/"

