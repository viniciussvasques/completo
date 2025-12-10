# ⚡ Ações Imediatas - O que Fazer Agora

## 📋 Resumo Rápido

Baseado na imagem do Mailcow, você precisa corrigir **3 registros**:

---

## 🎯 Ação 1: Corrigir TLSA no Cloudflare (PODE FAZER AGORA)

### ✅ Este você pode corrigir sozinho no Cloudflare:

1. **Acesse:** https://dash.cloudflare.com
2. **Selecione:** `innexar.app`
3. **Vá em:** DNS → Records
4. **Procure pelo registro:** `_25._tcp.mail` (tipo TLSA)
5. **Edite e altere o conteúdo para:**
   ```
   3 1 1 4a21663b03dbe9df0dd1b007b4f1b4f56bd956a6d139953cc427b2800e71341
   ```
6. **Salve**

**Tempo:** 2 minutos  
**Resultado:** Aparecerá como ✅ no Mailcow após alguns minutos

---

## 🎯 Ação 2: Configurar PTR IPv4 (PRECISA DO PROVEDOR)

### ⚠️ Este precisa ser feito no provedor do IP (99.network):

**O que fazer:**
1. Acesse o painel do seu provedor de VPS (99.network ou quem fornece o IP)
2. Procure por "DNS Reverso", "Reverse DNS" ou "PTR Records"
3. Configure:
   - **IP:** `38.100.203.70`
   - **Hostname:** `mail.innexar.app`

**Se não encontrar a opção:**
- Abra um ticket de suporte
- Solicite: "Preciso configurar o DNS reverso (PTR) para o IP 38.100.203.70 apontando para mail.innexar.app"

**Tempo:** Depende do provedor (pode levar algumas horas)  
**Resultado:** Aparecerá como ✅ no Mailcow após propagação

---

## 🎯 Ação 3: Configurar PTR IPv6 (OPCIONAL)

### ⚠️ Mesmo processo do IPv4:

**O que fazer:**
1. No mesmo painel do provedor
2. Configure PTR para IPv6:
   - **IP:** `2607:a540:0400:3053:0000:0000:0000:0001`
   - **Hostname:** `mail.innexar.app`

**Tempo:** Depende do provedor  
**Resultado:** Aparecerá como ✅ no Mailcow após propagação

---

## ✅ O que JÁ está correto (não precisa fazer nada):

- ✅ A record: `mail.innexar.app` → `38.100.203.70`
- ✅ AAAA record: `mail.innexar.app` → `2607:a540:0400:3053::1`
- ✅ MX record: `innexar.app` → `mail.innexar.app`
- ✅ CNAME: `autodiscover.innexar.app` → `mail.innexar.app`
- ✅ CNAME: `autoconfig.innexar.app` → `mail.innexar.app`
- ✅ SRV: `_autodiscover._tcp.innexar.app`
- ✅ SPF: TXT record
- ✅ DMARC: TXT record
- ✅ DKIM: TXT record

---

## 🚀 Ordem de Prioridade:

1. **AGORA:** Corrigir TLSA no Cloudflare (2 minutos)
2. **HOJE:** Solicitar PTR IPv4 no provedor (abrir ticket)
3. **OPCIONAL:** Solicitar PTR IPv6 no provedor

---

## ⚠️ Importante:

**Os registros PTR não impedem o email de funcionar**, mas:
- ✅ Melhoram a deliverability (emails chegam na caixa de entrada)
- ✅ Reduzem avisos nos logs
- ✅ Alguns servidores podem rejeitar emails sem PTR

**O Outlook deve funcionar mesmo sem PTR configurado!**

---

## 🔍 Verificar Depois:

Após fazer as correções, aguarde alguns minutos e verifique:

```bash
# Verificar PTR IPv4
dig +short -x 38.100.203.70

# Deve retornar: mail.innexar.app
```

No Mailcow:
1. Acesse: https://mail.innexar.app
2. Vá em **Configuration** → **DNS Records**
3. Verifique se os registros agora mostram ✅ verde

---

**Última atualização:** Dezembro 2024





