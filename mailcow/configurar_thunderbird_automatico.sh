#!/bin/bash

# Script para criar arquivo de configuração do Thunderbird
# que permite importar todas as contas automaticamente

set -e

# Cores
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo "=========================================="
echo "  Configuração Automática - Thunderbird"
echo "=========================================="
echo ""

# Configurações
IMAP_SERVER="mail.innexar.app"
IMAP_PORT="993"
SMTP_SERVER="mail.innexar.app"
SMTP_PORT="587"
PASSWORD="Dhv@787475"

# Criar diretório de saída
OUTPUT_DIR="thunderbird_config"
mkdir -p "$OUTPUT_DIR"

echo -e "${BLUE}📧 Criando arquivos de configuração...${NC}"
echo ""

# Função para criar arquivo de conta individual
criar_conta_thunderbird() {
    local email=$1
    local nome=$2
    local empresa=$3
    
    local arquivo="${OUTPUT_DIR}/thunderbird_${email//[@.]/_}.cfg"
    
    cat > "$arquivo" <<EOF
# Configuração Thunderbird para: $email
# Empresa: $empresa

# Para importar no Thunderbird:
# 1. Abra o Thunderbird
# 2. Menu → Configurações de Conta → Adicionar Conta de Email
# 3. Digite: $email
# 4. Digite senha: $PASSWORD
# 5. O Thunderbird detectará automaticamente as configurações
# 6. Ou configure manualmente usando os dados abaixo

# CONFIGURAÇÃO MANUAL (se AutoDiscover não funcionar):
# Tipo: IMAP
# Servidor IMAP: $IMAP_SERVER
# Porta IMAP: $IMAP_PORT
# Segurança: SSL/TLS
# Usuário: $email
# Senha: $PASSWORD

# Servidor SMTP: $SMTP_SERVER
# Porta SMTP: $SMTP_PORT
# Segurança: STARTTLS
# Autenticação: Sim
# Usuário: $email
# Senha: $PASSWORD
EOF
    
    echo -e "${GREEN}✅ Criado: $arquivo${NC}"
}

# Contas INNEXAR.APP
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}  INNEXAR.APP (English)${NC}"
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

criar_conta_thunderbird "info@innexar.app" "Info Innexar" "Innexar"
criar_conta_thunderbird "contact@innexar.app" "Contact Innexar" "Innexar"
criar_conta_thunderbird "commercial@innexar.app" "Commercial Innexar" "Innexar"
criar_conta_thunderbird "sales@innexar.app" "Sales Innexar" "Innexar"
criar_conta_thunderbird "support@innexar.app" "Support Innexar" "Innexar"
criar_conta_thunderbird "admin@innexar.app" "Admin Innexar" "Innexar"
criar_conta_thunderbird "noreply@innexar.app" "No Reply Innexar" "Innexar"
criar_conta_thunderbird "marketing@innexar.app" "Marketing Innexar" "Innexar"
criar_conta_thunderbird "finance@innexar.app" "Finance Innexar" "Innexar"

# Contas MECANICA365.COM
echo ""
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}  MECANICA365.COM (Português)${NC}"
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

criar_conta_thunderbird "info@mecanica365.com" "Info Mecânica 365" "Mecânica 365"
criar_conta_thunderbird "contato@mecanica365.com" "Contato Mecânica 365" "Mecânica 365"
criar_conta_thunderbird "comercial@mecanica365.com" "Comercial Mecânica 365" "Mecânica 365"
criar_conta_thunderbird "vendas@mecanica365.com" "Vendas Mecânica 365" "Mecânica 365"
criar_conta_thunderbird "suporte@mecanica365.com" "Suporte Mecânica 365" "Mecânica 365"
criar_conta_thunderbird "admin@mecanica365.com" "Admin Mecânica 365" "Mecânica 365"
criar_conta_thunderbird "noreply@mecanica365.com" "No Reply Mecânica 365" "Mecânica 365"
criar_conta_thunderbird "marketing@mecanica365.com" "Marketing Mecânica 365" "Mecânica 365"
criar_conta_thunderbird "financeiro@mecanica365.com" "Financeiro Mecânica 365" "Mecânica 365"

# Criar arquivo resumo
echo ""
echo -e "${BLUE}📄 Criando arquivo resumo...${NC}"

cat > "${OUTPUT_DIR}/RESUMO_THUNDERBIRD.txt" <<EOF
═══════════════════════════════════════════════════════════════
  CONFIGURAÇÃO THUNDERBIRD - TODAS AS CONTAS
═══════════════════════════════════════════════════════════════

SENHA PARA TODAS: $PASSWORD

SERVIDORES:
  IMAP: $IMAP_SERVER:$IMAP_PORT (SSL/TLS)
  SMTP: $SMTP_SERVER:$SMTP_PORT (STARTTLS)

═══════════════════════════════════════════════════════════════
  INNEXAR.APP (9 contas)
═══════════════════════════════════════════════════════════════

1. info@innexar.app
2. contact@innexar.app
3. commercial@innexar.app
4. sales@innexar.app
5. support@innexar.app
6. admin@innexar.app
7. noreply@innexar.app
8. marketing@innexar.app
9. finance@innexar.app

═══════════════════════════════════════════════════════════════
  MECANICA365.COM (9 contas)
═══════════════════════════════════════════════════════════════

1. info@mecanica365.com
2. contato@mecanica365.com
3. comercial@mecanica365.com
4. vendas@mecanica365.com
5. suporte@mecanica365.com
6. admin@mecanica365.com
7. noreply@mecanica365.com
8. marketing@mecanica365.com
9. financeiro@mecanica365.com

═══════════════════════════════════════════════════════════════
  COMO CONFIGURAR NO THUNDERBIRD
═══════════════════════════════════════════════════════════════

MÉTODO 1: AutoDiscover (Mais Rápido)
1. Abra o Thunderbird
2. Menu → Configurações de Conta → Adicionar Conta de Email
3. Digite o email (ex: info@innexar.app)
4. Digite a senha: $PASSWORD
5. O Thunderbird detectará automaticamente!
6. Repita para cada conta

MÉTODO 2: Configuração Manual
1. Menu → Configurações de Conta → Adicionar Conta de Email
2. Clique em "Configuração Manual"
3. Preencha:
   - Tipo: IMAP
   - Servidor: $IMAP_SERVER
   - Porta: $IMAP_PORT
   - SSL/TLS: Sim
   - Usuário: email@dominio.com
   - Senha: $PASSWORD
4. SMTP:
   - Servidor: $SMTP_SERVER
   - Porta: $SMTP_PORT
   - STARTTLS: Sim
   - Autenticação: Sim

ORGANIZAÇÃO:
- O Thunderbird organiza automaticamente por conta
- Você pode criar pastas para cada empresa
- Use Filtros de Mensagem para organizar automaticamente

═══════════════════════════════════════════════════════════════
EOF

echo -e "${GREEN}✅ Arquivo resumo criado!${NC}"

# Criar script de importação automática (ISPDB)
echo ""
echo -e "${BLUE}📄 Criando arquivo ISPDB para AutoDiscover...${NC}"

cat > "${OUTPUT_DIR}/ispdb_config.json" <<EOF
{
  "version": "1.0",
  "domains": {
    "innexar.app": {
      "imap": {
        "hostname": "$IMAP_SERVER",
        "port": $IMAP_PORT,
        "socketType": "SSL",
        "username": "%EMAILADDRESS%",
        "authentication": "password-cleartext"
      },
      "smtp": {
        "hostname": "$SMTP_SERVER",
        "port": $SMTP_PORT,
        "socketType": "STARTTLS",
        "username": "%EMAILADDRESS%",
        "authentication": "password-cleartext"
      }
    },
    "mecanica365.com": {
      "imap": {
        "hostname": "$IMAP_SERVER",
        "port": $IMAP_PORT,
        "socketType": "SSL",
        "username": "%EMAILADDRESS%",
        "authentication": "password-cleartext"
      },
      "smtp": {
        "hostname": "$SMTP_SERVER",
        "port": $SMTP_PORT,
        "socketType": "STARTTLS",
        "username": "%EMAILADDRESS%",
        "authentication": "password-cleartext"
      }
    }
  }
}
EOF

echo -e "${GREEN}✅ Arquivo ISPDB criado!${NC}"

echo ""
echo "=========================================="
echo -e "${GREEN}✅ Configuração concluída!${NC}"
echo "=========================================="
echo ""
echo -e "${BLUE}📁 Arquivos criados em: ${OUTPUT_DIR}/${NC}"
echo ""
echo "📋 Arquivos disponíveis:"
echo "   - RESUMO_THUNDERBIRD.txt (guia completo)"
echo "   - thunderbird_*.cfg (18 arquivos, um para cada conta)"
echo "   - ispdb_config.json (configuração AutoDiscover)"
echo ""
echo -e "${YELLOW}💡 Próximo passo:${NC}"
echo "   1. Instale o Thunderbird"
echo "   2. Use o arquivo RESUMO_THUNDERBIRD.txt como guia"
echo "   3. Configure as contas (AutoDiscover funciona no Thunderbird!)"
echo ""

