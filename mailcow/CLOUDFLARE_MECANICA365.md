# ☁️ Configuração Cloudflare para mecanica365.com com Proxy

## ✅ Você PODE Usar Proxy no Domínio Principal!

Se `mecanica365.com` está no Cloudflare com proxy, está tudo bem! Apenas os **subdomínios de email** precisam estar sem proxy.

## 🎯 Configuração Correta

### No Cloudflare (mecanica365.com):

**Com Proxy (Laranja) - OK:**
```
mecanica365.com              → Proxy ON ✅ (para site web)
www.mecanica365.com          → Proxy ON ✅ (para site web)
```

**DNS Apenas (Cinza) - OBRIGATÓRIO:**
```
autodiscover.mecanica365.com → Proxy OFF ⚠️ (para email)
autoconfig.mecanica365.com   → Proxy OFF ⚠️ (para email)
mail.mecanica365.com         → Proxy OFF ⚠️ (se criar, para email)
```

## 📋 Passo a Passo no Cloudflare

### 1. Acesse o Cloudflare Dashboard

1. Vá em: https://dash.cloudflare.com
2. Selecione o domínio `mecanica365.com`
3. Vá em **DNS** → **Records**

### 2. Configure autodiscover.mecanica365.com

**Se já existe:**
- Encontre o registro `autodiscover` (tipo CNAME ou A)
- Clique para editar
- **Clique no ícone laranja (cloud)** para desativar
- Deve ficar **cinza** (sem nuvem)
- **Value**: `mail.innexar.app`
- Clique em **Save**

**Se não existe, crie:**
- Clique em **Add record**
- **Type**: CNAME
- **Name**: `autodiscover`
- **Target**: `mail.innexar.app`
- **Proxy status**: **OFF** (cinza) ⚠️ IMPORTANTE
- Clique em **Save**

### 3. Configure autoconfig.mecanica365.com

**Se já existe:**
- Encontre o registro `autoconfig` (tipo CNAME ou A)
- Clique para editar
- **Clique no ícone laranja (cloud)** para desativar
- Deve ficar **cinza** (sem nuvem)
- **Value**: `mail.innexar.app`
- Clique em **Save**

**Se não existe, crie:**
- Clique em **Add record**
- **Type**: CNAME
- **Name**: `autoconfig`
- **Target**: `mail.innexar.app`
- **Proxy status**: **OFF** (cinza) ⚠️ IMPORTANTE
- Clique em **Save**

### 4. Configure o Registro MX

**Se já existe:**
- Encontre o registro MX para `mecanica365.com`
- Clique para editar
- **Value**: `mail.innexar.app`
- **Priority**: `10`
- **Proxy**: Não se aplica a MX (sempre sem proxy)
- Clique em **Save**

**Se não existe, crie:**
- Clique em **Add record**
- **Type**: MX
- **Name**: `@` ou deixe em branco
- **Mail server**: `mail.innexar.app`
- **Priority**: `10`
- Clique em **Save**

### 5. Configure o Registro SPF (TXT)

**Se já existe:**
- Encontre o registro TXT para `mecanica365.com`
- Clique para editar
- **Value**: `v=spf1 mx a:mail.innexar.app ~all`
- Clique em **Save**

**Se não existe, crie:**
- Clique em **Add record**
- **Type**: TXT
- **Name**: `@` ou deixe em branco
- **Content**: `v=spf1 mx a:mail.innexar.app ~all`
- Clique em **Save**

### 6. Configure o Registro SRV (Opcional, mas recomendado)

**Crie novo registro:**
- Clique em **Add record**
- **Type**: SRV
- **Name**: `_autodiscover._tcp`
- **Service**: `_autodiscover`
- **Proto**: `_tcp`
- **Priority**: `0`
- **Weight**: `0`
- **Port**: `443`
- **Target**: `mail.innexar.app`
- Clique em **Save**

## ✅ Resumo Visual

```
mecanica365.com (Cloudflare)
├── mecanica365.com          → 🟠 Proxy ON (site web)
├── www.mecanica365.com      → 🟠 Proxy ON (site web)
├── autodiscover.mecanica365.com → ⚪ Proxy OFF (email)
├── autoconfig.mecanica365.com   → ⚪ Proxy OFF (email)
└── MX: mail.innexar.app     → ⚪ Sem proxy (sempre)
```

## 🔍 Verificação

Após configurar, aguarde alguns minutos e verifique:

```bash
# Deve retornar mail.innexar.app (não IPs do Cloudflare)
dig CNAME autodiscover.mecanica365.com +short

# Deve retornar mail.innexar.app (não IPs do Cloudflare)
dig CNAME autoconfig.mecanica365.com +short

# Deve retornar mail.innexar.app
dig MX mecanica365.com +short
```

## ⚠️ Importante

- ✅ O domínio principal `mecanica365.com` **PODE** ter proxy
- ❌ Os subdomínios de email **NÃO PODEM** ter proxy
- ✅ MX records nunca têm proxy (não se aplica)
- ✅ TXT records (SPF, DKIM, DMARC) podem ter proxy (mas não é necessário)

## 🎯 Regra de Ouro

**Para email funcionar:**
- Qualquer subdomínio usado para email (autodiscover, autoconfig, mail) → **Proxy OFF**
- Domínio principal e subdomínios web → **Proxy ON** (opcional)

## 🆘 Se Ainda Não Funcionar

1. Aguarde propagação DNS (pode levar até 24h, geralmente é mais rápido)
2. Limpe cache do DNS: `dig @8.8.8.8 CNAME autodiscover.mecanica365.com`
3. Verifique no Mailcow se os registros aparecem como corretos
4. Reinicie o acme-mailcow: `docker compose restart acme-mailcow`

