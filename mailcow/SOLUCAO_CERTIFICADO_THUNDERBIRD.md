# 🔒 Solução: Certificado Auto-Assinado no Thunderbird

## ⚠️ Problema Identificado

O certificado do servidor é **auto-assinado** (self-signed), por isso o Thunderbird está reclamando.

**Status do certificado:**
- ✅ Certificado existe e funciona
- ⚠️ É auto-assinado (não é Let's Encrypt)
- ⚠️ Thunderbird não confia automaticamente

---

## ✅ Solução Imediata (Agora)

### Na tela que você está vendo:

1. **Clique em "Get Certificate"**
   - Isso vai buscar o certificado do servidor
   - Aguarde alguns segundos

2. **Após carregar:**
   - O botão "View..." deve ficar habilitado
   - Clique em **"View..."** para ver os detalhes

3. **Verificar:**
   - Deve mostrar: `CN=mail.innexar.app`
   - Issuer: `mailcow` (é auto-assinado, mas está OK)

4. **Confirmar:**
   - A checkbox "Permanently store this exception" já deve estar marcada
   - O botão **"Confirm Security Exception"** deve ficar habilitado
   - Clique em **"Confirm Security Exception"**

5. **Pronto!** ✅
   - A conta será configurada
   - Você não verá mais este aviso para este servidor

---

## 🔧 Solução Permanente: Configurar Let's Encrypt

Se quiser um certificado válido (recomendado):

### Verificar se Let's Encrypt está configurado:

```bash
cd /projetos/mailcow
docker compose logs acme-mailcow | grep -i "let's encrypt\|certificate"
```

### Configurar Let's Encrypt no Mailcow:

1. Acesse: https://mail.innexar.app
2. Vá em: **Configuration** → **SSL/TLS**
3. Configure Let's Encrypt se ainda não estiver configurado

---

## 💡 Por que Aceitar é Seguro?

- ✅ Você está se conectando ao **seu próprio servidor**
- ✅ O certificado é do Mailcow (confiável)
- ✅ A conexão ainda é **criptografada** (SSL/TLS)
- ✅ Apenas o aviso de confiança que muda

**É seguro aceitar a exceção!** ✅

---

## 🚀 Depois de Aceitar

Após aceitar a exceção:
- ✅ A conta será configurada automaticamente
- ✅ Todas as outras contas do mesmo servidor também funcionarão
- ✅ Você não precisará aceitar novamente para outras contas

---

## ✅ Resumo Rápido

**Na tela do Thunderbird:**
1. Clique em **"Get Certificate"**
2. Aguarde carregar
3. Clique em **"Confirm Security Exception"**
4. Pronto! ✅

**Isso resolve o problema e a conta será configurada!** 🎉

