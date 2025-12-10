# 🔧 Configurar DNS Reverso (PTR Records)

## ⚠️ Problema Identificado

Nos logs do Mailcow, vemos este aviso:
```
warning: hostname mia-38-100-203-70.ip4.99.network does not resolve to address 38.100.203.70
```

E na página de DNS Records do Mailcow, os registros PTR (DNS reverso) não estão corretos:

### ❌ Registros que precisam ser corrigidos:

1. **PTR IPv4:** `70.203.100.38.in-addr.arpa`
   - **Atual:** `mia-38-100-203-70.ip4.99.network`
   - **Deveria ser:** `mail.innexar.app`

2. **PTR IPv6:** `1.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.3.5.0.3.0.0.4.0.0.4.5.a.7.0.6.2.ip6.arpa`
   - **Atual:** `2607-a540-0400-3053-0000-0000-0000-0001.ip6.99.network`
   - **Deveria ser:** `mail.innexar.app`

3. **TLSA:** `_25._tcp.mail.innexar.app`
   - O registro TLSA também não está correto (mas isso é menos crítico)

---

## 🎯 Como Configurar DNS Reverso (PTR)

### ⚠️ IMPORTANTE:
Os registros PTR (DNS reverso) **NÃO podem ser configurados no Mailcow ou no Cloudflare**. Eles precisam ser configurados no **provedor de hospedagem/VPS** que fornece o IP.

### Para o IP: `38.100.203.70`

Você precisa configurar o PTR record no seu provedor de hospedagem (99.network ou quem fornece o IP).

---

## 📋 Passo a Passo

### 1. Identificar o Provedor do IP

O IP `38.100.203.70` pertence à rede `99.network` (conforme visto no hostname atual).

### 2. Acessar o Painel do Provedor

1. Acesse o painel de controle do seu provedor de VPS/hospedagem
2. Procure por:
   - **DNS Reverso**
   - **Reverse DNS**
   - **PTR Records**
   - **rDNS**

### 3. Configurar o PTR Record

Para o IP `38.100.203.70`, configure:

**Registro PTR:**
- **IP:** `38.100.203.70`
- **Hostname:** `mail.innexar.app`

**Nota:** O formato do registro PTR é o IP invertido:
- IP: `38.100.203.70`
- PTR: `70.203.100.38.in-addr.arpa` → `mail.innexar.app`

### 4. Para IPv6 (se aplicável)

Para o IPv6 `2607:a540:0400:3053:0000:0000:0000:0001`:

**Registro PTR IPv6:**
- **IP:** `2607:a540:0400:3053:0000:0000:0000:0001`
- **Hostname:** `mail.innexar.app`

**Nota:** O formato do PTR IPv6 é o IP invertido em formato hexadecimal:
- IP: `2607:a540:0400:3053:0000:0000:0000:0001`
- PTR: `1.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.3.5.0.3.0.0.4.0.0.4.5.a.7.0.6.2.ip6.arpa` → `mail.innexar.app`

---

## 🔍 Verificar Configuração

Após configurar, aguarde alguns minutos e verifique:

### Via linha de comando:

```bash
# Verificar PTR IPv4
dig +short -x 38.100.203.70

# Deve retornar: mail.innexar.app

# Verificar PTR IPv6
dig +short -x 2607:a540:0400:3053:0000:0000:0000:0001

# Deve retornar: mail.innexar.app
```

### Via painel do Mailcow:

1. Acesse: https://mail.innexar.app
2. Vá em **Configuration** → **DNS Records**
3. Verifique se os registros PTR agora mostram ✅ (checkmark verde)

---

## 🆘 Se não conseguir configurar no provedor

Alguns provedores não permitem configurar PTR records diretamente. Nesse caso:

1. **Contate o suporte do provedor** e solicite:
   - "Preciso configurar o DNS reverso (PTR) para o IP 38.100.203.70"
   - "Quero que aponte para mail.innexar.app"

2. **Alternativa:** Se o provedor não permitir, isso não impede o funcionamento do email, mas pode causar:
   - Alguns servidores de email podem rejeitar emails
   - Avisos nos logs (mas não crítico)

---

## ✅ Registros que estão corretos

Estes registros já estão configurados corretamente:
- ✅ A record: `mail.innexar.app` → `38.100.203.70`
- ✅ AAAA record: `mail.innexar.app` → `2607:a540:0400:3053:0000:0000:0000:0001`
- ✅ MX record: `innexar.app` → `mail.innexar.app`
- ✅ CNAME: `autodiscover.innexar.app` → `mail.innexar.app`
- ✅ CNAME: `autoconfig.innexar.app` → `mail.innexar.app`
- ✅ SRV: `_autodiscover._tcp.innexar.app`
- ✅ SPF: TXT record configurado
- ✅ DMARC: TXT record configurado
- ✅ DKIM: TXT record configurado

---

## 📞 Próximos Passos

1. **Configure o PTR record no provedor de hospedagem**
2. **Aguarde propagação (pode levar até 24h, mas geralmente é mais rápido)**
3. **Verifique no painel do Mailcow**
4. **Teste novamente a conexão do Outlook**

---

**Última atualização:** Dezembro 2024





