# 🔧 Configuração de Registros DNS Faltantes no Cloudflare

## 📋 Registros que Precisam ser Configurados

Baseado na verificação do Mailcow, os seguintes registros precisam ser adicionados/corrigidos no Cloudflare:

---

## ✅ 1. Registro MX para innexar.app

**Status:** Mostra `2` mas deveria ser `mail.innexar.app`

### No Cloudflare:
1. Acesse: https://dash.cloudflare.com
2. Selecione o domínio `innexar.app`
3. Vá em **DNS** → **Records**
4. Procure por um registro MX existente para `innexar.app`
5. Se existir, edite. Se não existir, clique em **Add record**

**Configuração:**
```
Type: MX
Name: @ (ou deixe em branco para o domínio raiz)
Mail server: mail.innexar.app
Priority: 10
TTL: Auto
```

**Nota:** Registros MX não têm opção de proxy no Cloudflare (sempre sem proxy)

---

## ✅ 2. CNAME para autodiscover.innexar.app

**Status:** Mostra `1` mas deveria ser `mail.innexar.app`

### No Cloudflare:
1. Vá em **DNS** → **Records**
2. Procure por `autodiscover` (tipo CNAME ou A)
3. Se existir como A record, delete e crie como CNAME
4. Se não existir, clique em **Add record**

**Configuração:**
```
Type: CNAME
Name: autodiscover
Target: mail.innexar.app
Proxy status: OFF (cinza) ⚠️ IMPORTANTE
TTL: Auto
```

**⚠️ CRÍTICO:** O proxy deve estar **DESLIGADO** (cinza), não laranja!

---

## ✅ 3. CNAME para autoconfig.innexar.app

**Status:** Mostra `1` mas deveria ser `mail.innexar.app`

### No Cloudflare:
1. Vá em **DNS** → **Records**
2. Procure por `autoconfig` (tipo CNAME ou A)
3. Se existir como A record, delete e crie como CNAME
4. Se não existir, clique em **Add record**

**Configuração:**
```
Type: CNAME
Name: autoconfig
Target: mail.innexar.app
Proxy status: OFF (cinza) ⚠️ IMPORTANTE
TTL: Auto
```

**⚠️ CRÍTICO:** O proxy deve estar **DESLIGADO** (cinza), não laranja!

---

## ✅ 4. SRV para _autodiscover._tcp.innexar.app

**Status:** Mostra `2` mas deveria ser `mail.innexar.app 443`

### No Cloudflare:
1. Vá em **DNS** → **Records**
2. Procure por um registro SRV `_autodiscover._tcp`
3. Se existir, edite. Se não existir, clique em **Add record**

**Configuração:**
```
Type: SRV
Name: _autodiscover._tcp
Service: _autodiscover
Proto: _tcp
Priority: 0
Weight: 0
Port: 443
Target: mail.innexar.app
TTL: Auto
```

**Nota:** Registros SRV não têm opção de proxy no Cloudflare

---

## ✅ 5. TLSA para _25._tcp.mail.innexar.app

**Status:** Mostra `2` mas deveria ser `3 1 1 6a07b16327e92200b98a7348974530ffdea1ab98d616355665d4cf5ad049a3b4`

### No Cloudflare:
1. Vá em **DNS** → **Records**
2. Procure por um registro TLSA `_25._tcp.mail`
3. Se existir, edite. Se não existir, clique em **Add record**

**Configuração:**
```
Type: TLSA
Name: _25._tcp.mail
Usage: 3
Selector: 1
Matching type: 1
Certificate: 6a07b16327e92200b98a7348974530ffdea1ab98d616355665d4cf5ad049a3b4
TTL: Auto
```

**Valor completo a ser inserido:**
```
3 1 1 6a07b16327e92200b98a7348974530ffdea1ab98d616355665d4cf5ad049a3b4
```

**Nota:** No Cloudflare, você pode precisar inserir o valor completo no campo de conteúdo do registro TLSA.

---

## ✅ 6. TXT para _dmarc.innexar.app

**Status:** Tem valor mas sem checkmark verde

### No Cloudflare:
1. Vá em **DNS** → **Records**
2. Procure por um registro TXT `_dmarc`
3. Se existir, edite. Se não existir, clique em **Add record**

**Configuração:**
```
Type: TXT
Name: _dmarc
Content: v=DMARC1;p=quarantine;rua=mailto:dmarc@innexar.app;ruf=mailto:dmarc@innexar.app;fo=1;adkim=r;aspf=r
TTL: Auto
```

**Valor completo:**
```
v=DMARC1;p=quarantine;rua=mailto:dmarc@innexar.app;ruf=mailto:dmarc@innexar.app;fo=1;adkim=r;aspf=r
```

---

## ✅ 7. TXT para dkim._domainkey.innexar.app

**Status:** Mostra `2` mas deveria ter a chave DKIM completa

### No Cloudflare:
1. Vá em **DNS** → **Records**
2. Procure por um registro TXT `dkim._domainkey`
3. Se existir, edite. Se não existir, clique em **Add record**

**Configuração:**
```
Type: TXT
Name: dkim._domainkey
Content: v=DKIM1;k=rsa;t=s;s=email;p=MIIBIJANBgkqhkiG9WOBAQEFAAOCAQ8AMIIBCgKCAQEAmIxU55Vup5ZhS1702didu5R83n09jTFSCx4CIhKMuCuR63/UqhLgDuKxfKT0c13bdq9vCpoE1qK0rRS4wevhnrbS5/hIZ2+QmBqGUvfnl0sHaUETLhVyUiqueifD0E+WJSUAHMOseZNTjM2TKK/cn2frXASqPOnJTmoYk4hT8XtrMrxDV3u50VKDimvS7e5ryb6QPCESCIARbd/WHTgaUPwCgyzNimd1J0eywTDqMV9shYY3V5W1pSig+mnBSN3zi08o+LwPiWWXSBbp8PMiaPxFFLFOSc1qE6lKnbUAicleVYeV70LME5hzfYvysgJbTyCSxfwBsvzkdnSc3s1wIDAQAB
TTL: Auto
```

**Valor completo (uma linha só):**
```
v=DKIM1;k=rsa;t=s;s=email;p=MIIBIJANBgkqhkiG9WOBAQEFAAOCAQ8AMIIBCgKCAQEAmIxU55Vup5ZhS1702didu5R83n09jTFSCx4CIhKMuCuR63/UqhLgDuKxfKT0c13bdq9vCpoE1qK0rRS4wevhnrbS5/hIZ2+QmBqGUvfnl0sHaUETLhVyUiqueifD0E+WJSUAHMOseZNTjM2TKK/cn2frXASqPOnJTmoYk4hT8XtrMrxDV3u50VKDimvS7e5ryb6QPCESCIARbd/WHTgaUPwCgyzNimd1J0eywTDqMV9shYY3V5W1pSig+mnBSN3zi08o+LwPiWWXSBbp8PMiaPxFFLFOSc1qE6lKnbUAicleVYeV70LME5hzfYvysgJbTyCSxfwBsvzkdnSc3s1wIDAQAB
```

**⚠️ IMPORTANTE:** A chave DKIM é muito longa. No Cloudflare, você pode precisar colar o valor completo no campo de conteúdo. Se o Cloudflare reclamar do tamanho, verifique se há limite de caracteres.

---

## ⚠️ 8. Registros PTR (IPv4 e IPv6)

**Status:** Mostram valores diferentes do esperado

### ⚠️ IMPORTANTE sobre PTR Records:

**Registros PTR NÃO são configurados no Cloudflare!**

Registros PTR (reverse DNS) são configurados no **provedor do seu IP**, não no Cloudflare. Você precisa:

1. **Contatar o provedor do seu IP** (99.network no seu caso)
2. **Solicitar a configuração do PTR reverso:**
   - Para IPv4: `70.203.100.38.in-addr.arpa` → `mail.innexar.app`
   - Para IPv6: `1.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.3.5.0.3.0.0.4.0.0.4.5.a.7.0.6.2.ip6.arpa` → `mail.innexar.app`

**Como verificar qual é seu provedor:**
```bash
whois 38.100.203.70
```

**Nota:** O Mailcow pode mostrar esses registros como incorretos até que o provedor configure o PTR reverso. Isso não impede o funcionamento do email, mas é recomendado para melhor deliverability.

---

## 📋 Checklist Completo

Marque conforme for configurando:

- [ ] MX record para `innexar.app` → `mail.innexar.app` (prioridade 10)
- [ ] CNAME `autodiscover.innexar.app` → `mail.innexar.app` (proxy OFF)
- [ ] CNAME `autoconfig.innexar.app` → `mail.innexar.app` (proxy OFF)
- [ ] SRV `_autodiscover._tcp.innexar.app` → `mail.innexar.app 443`
- [ ] TLSA `_25._tcp.mail.innexar.app` → valor completo
- [ ] TXT `_dmarc.innexar.app` → valor DMARC completo
- [ ] TXT `dkim._domainkey.innexar.app` → chave DKIM completa
- [ ] Contatar provedor para configurar PTR reverso (IPv4 e IPv6)

---

## 🔍 Verificação Após Configuração

Após configurar todos os registros, aguarde alguns minutos (propagação DNS) e verifique:

### 1. Verificar no Cloudflare:
- Todos os registros devem aparecer na lista de DNS
- CNAMEs devem ter proxy OFF (cinza)

### 2. Verificar via linha de comando:
```bash
# Verificar MX
dig MX innexar.app +short

# Verificar CNAMEs
dig CNAME autodiscover.innexar.app +short
dig CNAME autoconfig.innexar.app +short

# Verificar SRV
dig SRV _autodiscover._tcp.innexar.app +short

# Verificar TLSA
dig TLSA _25._tcp.mail.innexar.app +short

# Verificar TXT (DMARC)
dig TXT _dmarc.innexar.app +short

# Verificar TXT (DKIM)
dig TXT dkim._domainkey.innexar.app +short
```

### 3. Verificar no Mailcow:
1. Acesse: https://mail.innexar.app
2. Vá em **Configuration** → **DNS**
3. Todos os registros devem aparecer com checkmark verde ✅

---

## ⏱️ Tempo de Propagação

- **Cloudflare DNS**: Geralmente instantâneo ou alguns minutos
- **Propagação global**: Pode levar até 24 horas (geralmente é mais rápido)
- **PTR records**: Depende do provedor (pode levar algumas horas)

---

## 🆘 Problemas Comuns

### Registro não aparece como correto no Mailcow:

1. **Aguarde mais tempo** (propagação DNS)
2. **Verifique se o valor está exatamente correto** (sem espaços extras)
3. **Para CNAMEs, verifique se o proxy está OFF**
4. **Limpe cache do DNS local:**
   ```bash
   sudo systemd-resolve --flush-caches
   # ou
   sudo resolvectl flush-caches
   ```

### TLSA ou DKIM muito longos:

- No Cloudflare, cole o valor completo no campo de conteúdo
- Se houver erro, verifique se não há quebras de linha
- Certifique-se de que está tudo em uma única linha

### PTR records não podem ser configurados:

- Isso é normal! PTR records são configurados pelo provedor do IP
- Contate o suporte do 99.network para configurar
- O email funcionará mesmo sem PTR, mas é recomendado para melhor deliverability

---

## 📞 Suporte

Se após seguir todos os passos os registros ainda não aparecerem como corretos:

1. Verifique os logs do Mailcow: `docker compose logs -f`
2. Reinicie o acme-mailcow: `docker compose restart acme-mailcow`
3. Aguarde até 24 horas para propagação completa
4. Verifique se não há erros de digitação nos valores

