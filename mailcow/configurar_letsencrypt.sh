#!/bin/bash

# Script para habilitar e configurar Let's Encrypt no Mailcow
# Isso gerará certificados válidos para IMAP/SMTP

set -e

# Cores
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo "=========================================="
echo "  Configurar Let's Encrypt no Mailcow"
echo "=========================================="
echo ""

cd /projetos/mailcow

# Verificar se mailcow.conf existe
if [ ! -f mailcow.conf ]; then
    echo -e "${RED}❌ Arquivo mailcow.conf não encontrado!${NC}"
    exit 1
fi

# Fazer backup
echo -e "${BLUE}📋 Fazendo backup do mailcow.conf...${NC}"
cp mailcow.conf mailcow.conf.backup.$(date +%Y%m%d_%H%M%S)
echo -e "${GREEN}✅ Backup criado!${NC}"
echo ""

# Verificar configuração atual
echo -e "${BLUE}📋 Configuração atual:${NC}"
SKIP_LETS_ENCRYPT=$(grep "^SKIP_LETS_ENCRYPT=" mailcow.conf | cut -d'=' -f2)
HTTP_PORT=$(grep "^HTTP_PORT=" mailcow.conf | cut -d'=' -f2)
HTTPS_PORT=$(grep "^HTTPS_PORT=" mailcow.conf | cut -d'=' -f2)
HTTP_BIND=$(grep "^HTTP_BIND=" mailcow.conf | cut -d'=' -f2)
HTTPS_BIND=$(grep "^HTTPS_BIND=" mailcow.conf | cut -d'=' -f2)

echo "  SKIP_LETS_ENCRYPT: $SKIP_LETS_ENCRYPT"
echo "  HTTP_PORT: $HTTP_PORT"
echo "  HTTPS_PORT: $HTTPS_PORT"
echo "  HTTP_BIND: $HTTP_BIND"
echo "  HTTPS_BIND: $HTTPS_BIND"
echo ""

# Verificar se está usando Traefik
if [ "$HTTP_PORT" == "8081" ] && [ "$HTTPS_PORT" == "8443" ]; then
    echo -e "${YELLOW}⚠️  Detectado: Mailcow está usando portas internas (8081/8443)${NC}"
    echo -e "${YELLOW}   Isso indica que o Traefik está fazendo proxy reverso${NC}"
    echo ""
    echo -e "${BLUE}📋 Opções:${NC}"
    echo "1. Habilitar Let's Encrypt no Mailcow (recomendado para IMAP/SMTP)"
    echo "2. Manter Traefik gerenciando apenas HTTPS web"
    echo ""
    read -p "Deseja habilitar Let's Encrypt no Mailcow? (s/n): " habilitar
    
    if [ "$habilitar" != "s" ] && [ "$habilitar" != "S" ]; then
        echo -e "${YELLOW}⚠️  Cancelado. Mantendo configuração atual.${NC}"
        exit 0
    fi
    
    echo ""
    echo -e "${BLUE}📋 Para Let's Encrypt funcionar, o Mailcow precisa:${NC}"
    echo "   - Porta 80 acessível (para validação HTTP)"
    echo "   - Porta 443 acessível (para validação HTTPS)"
    echo ""
    echo -e "${YELLOW}⚠️  Se o Traefik está na frente, você precisa:${NC}"
    echo "   1. Configurar o Traefik para permitir validação Let's Encrypt"
    echo "   2. OU expor portas 80/443 diretamente do Mailcow"
    echo ""
    read -p "As portas 80/443 estão acessíveis para validação? (s/n): " portas_ok
    
    if [ "$portas_ok" != "s" ] && [ "$portas_ok" != "S" ]; then
        echo -e "${YELLOW}⚠️  Let's Encrypt precisa das portas 80/443 acessíveis${NC}"
        echo "   Configure o Traefik ou exponha as portas primeiro."
        exit 1
    fi
fi

# Habilitar Let's Encrypt
echo ""
echo -e "${BLUE}🔧 Habilitando Let's Encrypt...${NC}"

# Alterar SKIP_LETS_ENCRYPT
sed -i 's/^SKIP_LETS_ENCRYPT=y/SKIP_LETS_ENCRYPT=n/' mailcow.conf

# Se estiver usando portas internas, precisamos expor 80/443
if [ "$HTTP_PORT" == "8081" ] || [ "$HTTP_PORT" == "8080" ]; then
    echo -e "${YELLOW}⚠️  Ajustando portas para Let's Encrypt...${NC}"
    read -p "Expor porta 80 diretamente? (s/n): " expor_80
    if [ "$expor_80" == "s" ] || [ "$expor_80" == "S" ]; then
        sed -i 's/^HTTP_PORT=.*/HTTP_PORT=80/' mailcow.conf
        sed -i 's/^HTTP_BIND=.*/HTTP_BIND=/' mailcow.conf
    fi
    
    read -p "Expor porta 443 diretamente? (s/n): " expor_443
    if [ "$expor_443" == "s" ] || [ "$expor_443" == "S" ]; then
        sed -i 's/^HTTPS_PORT=.*/HTTPS_PORT=443/' mailcow.conf
        sed -i 's/^HTTPS_BIND=.*/HTTPS_BIND=/' mailcow.conf
    fi
fi

echo -e "${GREEN}✅ Let's Encrypt habilitado!${NC}"
echo ""

# Verificar configuração
echo -e "${BLUE}📋 Nova configuração:${NC}"
grep "^SKIP_LETS_ENCRYPT=" mailcow.conf
grep "^HTTP_PORT=" mailcow.conf
grep "^HTTPS_PORT=" mailcow.conf
echo ""

# Reiniciar acme-mailcow
echo -e "${BLUE}🔄 Reiniciando acme-mailcow...${NC}"
docker compose restart acme-mailcow

echo ""
echo -e "${GREEN}✅ Configuração aplicada!${NC}"
echo ""
echo -e "${YELLOW}⏳ Aguarde alguns minutos para o Let's Encrypt gerar os certificados...${NC}"
echo ""
echo "📋 Verificar logs:"
echo "   docker compose logs -f acme-mailcow"
echo ""
echo "📋 Verificar certificados:"
echo "   docker compose exec acme-mailcow ls -la /var/lib/acme/"
echo ""

