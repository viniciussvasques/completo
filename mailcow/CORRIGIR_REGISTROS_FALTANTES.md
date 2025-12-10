# 🔧 Corrigir Registros DNS Faltantes/Incorretos

## 📊 Análise da Imagem do Mailcow

Baseado na imagem que você mostrou, estes são os registros que precisam ser corrigidos:

---

## ❌ Registros que Precisam ser Corrigidos:

### 1. **PTR Record IPv4** (DNS Reverso)
- **Nome:** `70.203.100.38.in-addr.arpa`
- **Tipo:** `PTR`
- **Atual:** `mia-38-100-203-70.ip4.99.network` ❌
- **Deveria ser:** `mail.innexar.app` ✅

**⚠️ IMPORTANTE:** Este registro **NÃO pode ser configurado no Cloudflare**. Precisa ser configurado no **provedor do IP (99.network)**.

**Como corrigir:**
1. Acesse o painel do seu provedor de VPS/hospedagem (99.network)
2. Procure por "DNS Reverso", "Reverse DNS" ou "PTR Records"
3. Configure o PTR para o IP `38.100.203.70` apontar para `mail.innexar.app`
4. Ou contate o suporte do provedor solicitando a configuração

---

### 2. **PTR Record IPv6** (DNS Reverso IPv6)
- **Nome:** `1.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.3.5.0.3.0.0.4.0.0.4.5.a.7.0.6.2.ip6.arpa`
- **Tipo:** `PTR`
- **Atual:** `2607-a540-0400-3053-0000-0000-0000-0001.ip6.99.network` ❌
- **Deveria ser:** `mail.innexar.app` ✅

**⚠️ IMPORTANTE:** Mesmo caso do IPv4 - precisa ser configurado no provedor do IP.

---

### 3. **TLSA Record** (Opcional, mas recomendado)
- **Nome:** `_25._tcp.mail.innexar.app`
- **Tipo:** `TLSA`
- **Atual:** `3 1 1 6a07b16327e92200b98a7348974530ffdea1ab98d616355665d4cf5ad049a3b4` ❌
- **Deveria ser:** `3 1 1 4a21663b03dbe9df0dd1b007b4f1b4f56bd956a6d139953cc427b2800e71341` ✅

**Este pode ser corrigido no Cloudflare!**

**Como corrigir no Cloudflare:**
1. Acesse: https://dash.cloudflare.com
2. Selecione o domínio `innexar.app`
3. Vá em **DNS** → **Records**
4. Procure pelo registro TLSA `_25._tcp.mail`
5. Edite e altere o conteúdo para:
   ```
   3 1 1 4a21663b03dbe9df0dd1b007b4f1b4f56bd956a6d139953cc427b2800e71341
   ```
6. Salve

---

## ✅ Registros que Estão Corretos:

Estes registros já estão configurados corretamente (com ✅ verde):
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

## 🎯 Plano de Ação

### Prioridade ALTA (afeta deliverability):

1. **Configurar PTR Record IPv4** no provedor 99.network
   - Isso resolve o aviso nos logs: `hostname mia-38-100-203-70.ip4.99.network does not resolve`
   - Melhora a deliverability de emails

### Prioridade MÉDIA (recomendado):

2. **Corrigir TLSA Record** no Cloudflare
   - Melhora a segurança do SMTP

3. **Configurar PTR Record IPv6** no provedor (se usar IPv6)

---

## 📝 Instruções Detalhadas

### Para Configurar PTR no 99.network:

1. **Acesse o painel do 99.network** (ou seu provedor de VPS)
2. **Procure por:**
   - "DNS Reverso"
   - "Reverse DNS"
   - "PTR Records"
   - "rDNS"
3. **Configure:**
   - **IP:** `38.100.203.70`
   - **Hostname:** `mail.innexar.app`
4. **Aguarde propagação** (pode levar algumas horas)

**Se não encontrar a opção:**
- Contate o suporte do 99.network
- Solicite: "Preciso configurar o DNS reverso (PTR) para o IP 38.100.203.70 apontando para mail.innexar.app"

---

## 🔍 Verificar Após Configurar

Após configurar, aguarde alguns minutos e verifique:

```bash
# Verificar PTR IPv4
dig +short -x 38.100.203.70

# Deve retornar: mail.innexar.app
```

No painel do Mailcow:
1. Acesse: https://mail.innexar.app
2. Vá em **Configuration** → **DNS Records**
3. Verifique se o PTR agora mostra ✅ verde

---

## ⚠️ Nota Importante

**Os registros PTR não são críticos para o funcionamento básico do email**, mas:
- ✅ Melhoram a deliverability (emails chegam na caixa de entrada, não spam)
- ✅ Reduzem avisos nos logs
- ✅ Alguns servidores de email (como Gmail) podem rejeitar emails sem PTR correto

**O email deve funcionar mesmo sem PTR configurado**, mas é altamente recomendado configurar.

---

## 🆘 Se não conseguir configurar PTR

Se o provedor não permitir configurar PTR:
1. O email continuará funcionando
2. Você verá avisos nos logs (mas não críticos)
3. Alguns emails podem ir para spam em alguns provedores
4. Considere usar um relay SMTP externo (como SendGrid) se a deliverability for um problema

---

**Última atualização:** Dezembro 2024





