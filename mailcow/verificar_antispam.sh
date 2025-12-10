#!/bin/bash

# Script para verificar se SPF, DKIM e DMARC estão configurados corretamente

echo "🔍 Verificando Configuração Anti-Spam..."
echo ""

DOMAIN="mecanica365.com"

echo "=== SPF (Sender Policy Framework) ==="
SPF=$(dig TXT $DOMAIN +short | grep -i spf | head -1)
if [ -n "$SPF" ]; then
    echo "✅ SPF encontrado:"
    echo "   $SPF"
    
    if echo "$SPF" | grep -q "~all"; then
        echo "   ℹ️  Política: Soft fail (~all)"
    elif echo "$SPF" | grep -q "-all"; then
        echo "   ✅ Política: Hard fail (-all) - Mais rigoroso"
    elif echo "$SPF" | grep -q "\\+all"; then
        echo "   ⚠️  Política: Permite todos (+all) - Não recomendado"
    fi
else
    echo "❌ SPF não encontrado!"
fi

echo ""
echo "=== DKIM (DomainKeys Identified Mail) ==="
DKIM=$(dig TXT dkim._domainkey.$DOMAIN +short | head -1)
if [ -n "$DKIM" ]; then
    echo "✅ DKIM encontrado:"
    echo "   $DKIM" | cut -c1-80
    echo "   ... (chave truncada)"
    
    if echo "$DKIM" | grep -q "v=DKIM1"; then
        echo "   ✅ Formato correto (v=DKIM1)"
    fi
    
    KEY_LENGTH=$(echo "$DKIM" | grep -o "p=[^;]*" | cut -d= -f2 | wc -c)
    if [ "$KEY_LENGTH" -gt 200 ]; then
        echo "   ✅ Chave pública presente (${KEY_LENGTH} caracteres)"
    fi
else
    echo "❌ DKIM não encontrado!"
fi

echo ""
echo "=== DMARC (Domain-based Message Authentication) ==="
DMARC=$(dig TXT _dmarc.$DOMAIN +short | head -1)
if [ -n "$DMARC" ]; then
    echo "✅ DMARC encontrado:"
    echo "   $DMARC"
    
    if echo "$DMARC" | grep -q "p=none"; then
        echo "   ⚠️  Política: none (apenas monitora)"
    elif echo "$DMARC" | grep -q "p=quarantine"; then
        echo "   ✅ Política: quarantine (emails vão para spam)"
    elif echo "$DMARC" | grep -q "p=reject"; then
        echo "   ✅ Política: reject (emails são rejeitados) - Mais rigoroso"
    fi
    
    if echo "$DMARC" | grep -q "rua="; then
        RUA=$(echo "$DMARC" | grep -o "rua=[^;]*" | cut -d= -f2)
        echo "   ✅ Relatórios agregados: $RUA"
    fi
else
    echo "❌ DMARC não encontrado!"
fi

echo ""
echo "=== Resumo ==="
if [ -n "$SPF" ] && [ -n "$DKIM" ] && [ -n "$DMARC" ]; then
    echo "✅ Todos os registros estão configurados!"
    echo ""
    echo "📧 Próximos passos:"
    echo "   1. Aguarde 5-15 minutos para propagação DNS completa"
    echo "   2. Envie um email de teste para Gmail/Outlook"
    echo "   3. Verifique os headers do email (Mostrar original)"
    echo "   4. Procure por: SPF: PASS, DKIM: 'pass', DMARC: 'pass'"
else
    echo "⚠️  Alguns registros estão faltando!"
    echo "   Execute: ./configurar_antispam_completo.sh"
fi

