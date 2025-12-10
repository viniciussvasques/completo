# 🚀 Como Usar o Script de Configuração DNS

## ⚡ Configuração Automática Completa

O script `configurar_dns_completo_cloudflare.sh` configura **automaticamente** todos os registros DNS faltantes no Cloudflare.

## 📋 Pré-requisitos

1. **jq instalado** (para processar JSON):
   ```bash
   sudo apt-get update
   sudo apt-get install jq -y
   ```

2. **Token do Cloudflare** com permissões:
   - Zone → DNS → Edit
   - Para o domínio: `innexar.app`

## 🔐 Obter Token do Cloudflare

### Opção 1: Se já tem token no Traefik
O script tentará usar automaticamente o token do Traefik.

### Opção 2: Criar novo token
1. Acesse: https://dash.cloudflare.com/profile/api-tokens
2. Clique em **"Create Token"**
3. Use o template **"Edit zone DNS"**
4. Selecione a zona: **innexar.app**
5. Copie o token (será mostrado apenas uma vez!)

## ▶️ Executar o Script

```bash
cd /projetos/mailcow
./configurar_dns_completo_cloudflare.sh
```

O script irá:
1. ✅ Verificar se tem token (tenta pegar do Traefik primeiro)
2. ✅ Se não tiver, pedirá para você colar o token
3. ✅ Configurar todos os registros DNS automaticamente:
   - MX record
   - CNAME autodiscover
   - CNAME autoconfig
   - SRV _autodiscover._tcp
   - TLSA _25._tcp.mail
   - TXT _dmarc
   - TXT dkim._domainkey
   - Verificar A e AAAA records

## ✅ Verificar Resultado

### 1. No Cloudflare Dashboard
- Acesse: https://dash.cloudflare.com
- Vá em: DNS → Records
- Todos os registros devem aparecer

### 2. No Mailcow
- Acesse: https://mail.innexar.app
- Vá em: Configuration → DNS
- Aguarde alguns minutos e verifique se aparecem com ✅ verde

### 3. Via linha de comando
```bash
# Verificar MX
dig MX innexar.app +short

# Verificar CNAMEs
dig CNAME autodiscover.innexar.app +short
dig CNAME autoconfig.innexar.app +short

# Verificar SRV
dig SRV _autodiscover._tcp.innexar.app +short

# Verificar TXT
dig TXT _dmarc.innexar.app +short
dig TXT dkim._domainkey.innexar.app +short
```

## ⏱️ Tempo de Propagação

- **Cloudflare**: Geralmente instantâneo ou alguns minutos
- **Propagação global**: Pode levar até 24 horas (geralmente 5-15 minutos)
- **Mailcow verificar**: Aguarde 2-5 minutos após configurar

## 🆘 Problemas Comuns

### Erro: "jq não está instalado"
```bash
sudo apt-get install jq -y
```

### Erro: "Token inválido"
- Verifique se o token tem permissão "Zone → DNS → Edit"
- Verifique se o token é para a zona "innexar.app"
- Crie um novo token se necessário

### Erro: "Domínio não encontrado"
- Verifique se `innexar.app` está configurado no Cloudflare
- Verifique se você tem acesso ao domínio

### SRV ou TLSA não funcionam
- Alguns registros podem precisar ser configurados manualmente no Cloudflare
- O script mostrará instruções se isso acontecer

### Registros não aparecem como corretos no Mailcow
1. Aguarde mais tempo (propagação DNS)
2. Limpe cache DNS local:
   ```bash
   sudo systemd-resolve --flush-caches
   ```
3. Verifique se os valores estão corretos no Cloudflare
4. Reinicie o acme-mailcow:
   ```bash
   cd /projetos/mailcow
   docker compose restart acme-mailcow
   ```

## 📝 Nota sobre PTR Records

**PTR records NÃO são configurados no Cloudflare!**

Eles precisam ser configurados pelo **provedor do seu IP** (99.network):
- Contate o suporte do 99.network
- Solicite configuração de PTR reverso:
  - IPv4: `70.203.100.38.in-addr.arpa` → `mail.innexar.app`
  - IPv6: (verificar com provedor)

O email funcionará sem PTR, mas é recomendado para melhor deliverability.

## 🎯 Resumo

1. Instale jq: `sudo apt-get install jq -y`
2. Execute: `./configurar_dns_completo_cloudflare.sh`
3. Cole o token quando solicitado (ou use o do Traefik)
4. Aguarde alguns minutos
5. Verifique no Mailcow: Configuration → DNS

**Pronto! Todos os registros DNS estarão configurados! 🎉**

