# ✅ DNS Configurado Automaticamente

## 🎉 Configuração Concluída!

Usei a API do Cloudflare para configurar automaticamente os registros DNS.

## ✅ O que foi configurado:

### innexar.app (Cloudflare):
- ✅ `mail.innexar.app` → 38.100.203.70 (sem proxy)
- ✅ `autodiscover.innexar.app` → 38.100.203.70 (sem proxy)
- ✅ `autoconfig.innexar.app` → 38.100.203.70 (sem proxy)

### mecanica365.com (Cloudflare):
- ✅ `autodiscover.mecanica365.com` → mail.innexar.app (sem proxy)
- ✅ `autoconfig.mecanica365.com` → mail.innexar.app (sem proxy)
- ✅ `mecanica365.com` MX → mail.innexar.app
- ✅ `mecanica365.com` SPF → v=spf1 mx a:mail.innexar.app ~all

## ⏳ Propagação DNS

Os registros foram criados, mas podem levar alguns minutos para propagar completamente.

**Verificar propagação:**
```bash
cd /projetos/mailcow
./verificar_configuracao.sh
```

## 📋 Próximos Passos

1. **Aguarde 5-10 minutos** para propagação DNS completa
2. **Verifique no Mailcow**: Acesse o painel e veja se os registros aparecem como corretos
3. **Reinicie acme-mailcow** (já feito) para gerar certificados:
   ```bash
   cd /projetos/mailcow
   docker compose restart acme-mailcow
   ```

## 🔍 Verificação Manual

Após alguns minutos, verifique:

```bash
# Deve retornar 38.100.203.70
dig A mail.innexar.app +short

# Deve retornar mail.innexar.app
dig MX mecanica365.com +short

# Deve retornar mail.innexar.app
dig CNAME autodiscover.mecanica365.com +short
dig CNAME autoconfig.mecanica365.com +short
```

## 🆘 Se Algo Não Estiver Correto

Execute novamente o script:
```bash
cd /projetos/mailcow
./configurar_dns_cloudflare.sh
```

O script atualiza registros existentes ou cria novos conforme necessário.

