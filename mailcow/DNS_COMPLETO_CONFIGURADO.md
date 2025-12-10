# ✅ DNS Completo Configurado

## 🎉 Todos os Registros Configurados!

Configurei **TODOS** os registros DNS, incluindo os opcionais, via API do Cloudflare.

## ✅ Registros Configurados:

### innexar.app:
- ✅ `mail.innexar.app` A → 38.100.203.70 (sem proxy)
- ✅ `mail.innexar.app` AAAA → 2607:a540:0400:3053:0000:0000:0000:0001 (sem proxy)
- ✅ `autodiscover.innexar.app` A → 38.100.203.70 (sem proxy)
- ✅ `autoconfig.innexar.app` A → 38.100.203.70 (sem proxy)
- ✅ `_25._tcp.mail.innexar.app` TLSA → 3 1 1 6a07b16327e92200b98a7348974530ffdea1ab98d616355665d4cf5ad049a3b4 (opcional)

### mecanica365.com:
- ✅ `autodiscover.mecanica365.com` CNAME → mail.innexar.app (sem proxy)
- ✅ `autoconfig.mecanica365.com` CNAME → mail.innexar.app (sem proxy)
- ✅ `mecanica365.com` MX → mail.innexar.app (priority 10)
- ✅ `mecanica365.com` SPF → v=spf1 mx a:mail.innexar.app ~all
- ✅ `dkim._domainkey.mecanica365.com` TXT → v=DKIM1;k=rsa;t=s;s=email;p=... (opcional)
- ✅ `_dmarc.mecanica365.com` TXT → v=DMARC1;p=none;rua=mailto:dmarc@mecanica365.com (opcional)
- ✅ `_autodiscover._tcp.mecanica365.com` SRV → mail.innexar.app 443 (opcional)

## ⏳ Propagação DNS

Os registros foram criados, mas podem levar **5-15 minutos** para propagar completamente.

## 🔍 Verificação

Após alguns minutos, verifique no painel do Mailcow se todos os registros aparecem com ✅ (checkmark verde).

**Verificar via terminal:**
```bash
# Verificar registros principais
dig A mail.innexar.app +short
dig MX mecanica365.com +short
dig CNAME autodiscover.mecanica365.com +short

# Verificar registros opcionais
dig TXT dkim._domainkey.mecanica365.com +short
dig TXT _dmarc.mecanica365.com +short
dig TLSA _25._tcp.mail.innexar.app +short
dig SRV _autodiscover._tcp.mecanica365.com +short
```

## 📝 Notas

- **TLSA**: Registro opcional para DANE (DNS-Based Authentication of Named Entities)
- **SRV**: Registro opcional para autodiscover via SRV
- **DMARC**: Configurado como `p=none` inicialmente (pode ser alterado para `quarantine` ou `reject` depois)
- **DKIM**: Chave obtida do painel do Mailcow

## 🔄 Reexecutar Script

Se algum registro não aparecer corretamente, reexecute:
```bash
cd /projetos/mailcow
./configurar_dns_completo.sh
```

O script atualiza registros existentes ou cria novos conforme necessário.

