#!/bin/bash

echo "🔍 Verificando Configuração DNS..."
echo ""

echo "=== mail.innexar.app ==="
A_RECORD=$(dig A mail.innexar.app +short | head -1)
if [ "$A_RECORD" == "38.100.203.70" ]; then
    echo "✅ A record correto: $A_RECORD"
else
    echo "❌ A record incorreto: $A_RECORD (esperado: 38.100.203.70)"
fi

echo ""
echo "=== mecanica365.com ==="
MX_RECORD=$(dig MX mecanica365.com +short | awk '{print $2}' | head -1)
if [ "$MX_RECORD" == "mail.innexar.app." ]; then
    echo "✅ MX record correto: $MX_RECORD"
else
    echo "❌ MX record incorreto: $MX_RECORD (esperado: mail.innexar.app)"
fi

AUTODISCOVER=$(dig CNAME autodiscover.mecanica365.com +short | head -1)
if [ "$AUTODISCOVER" == "mail.innexar.app." ]; then
    echo "✅ autodiscover CNAME correto: $AUTODISCOVER"
else
    echo "❌ autodiscover CNAME incorreto: $AUTODISCOVER (esperado: mail.innexar.app)"
fi

AUTOCONFIG=$(dig CNAME autoconfig.mecanica365.com +short | head -1)
if [ "$AUTOCONFIG" == "mail.innexar.app." ]; then
    echo "✅ autoconfig CNAME correto: $AUTOCONFIG"
else
    echo "❌ autoconfig CNAME incorreto: $AUTOCONFIG (esperado: mail.innexar.app)"
fi

echo ""
echo "=== Verificação concluída ==="

