# 🔒 Resolver Problema de Certificado SSL no Thunderbird

## ⚠️ Problema: "Invalid Certificate" ou "Unable to obtain identification"

O Thunderbird está reclamando do certificado SSL do servidor. Isso é normal para certificados auto-assinados ou Let's Encrypt que não estão totalmente confiáveis.

---

## ✅ Solução: Aceitar a Exceção de Segurança

### Passo a Passo:

#### 1. Clique em "Get Certificate"
- Na tela que você está vendo, clique no botão **"Get Certificate"**
- Isso vai buscar o certificado do servidor

#### 2. Aguarde o Certificado Carregar
- O botão "View..." deve ficar habilitado
- Clique em **"View..."** para ver os detalhes do certificado

#### 3. Verificar o Certificado
- Verifique se o certificado é para `mail.innexar.app`
- Se for um certificado Let's Encrypt, está correto
- Se for auto-assinado, também pode aceitar (menos seguro, mas funciona)

#### 4. Confirmar a Exceção
- Marque a checkbox **"Permanently store this exception"** (já deve estar marcada)
- O botão **"Confirm Security Exception"** deve ficar habilitado
- Clique em **"Confirm Security Exception"**

#### 5. Pronto!
- A conta será configurada
- O certificado será aceito permanentemente

---

## 🔍 Se "Get Certificate" Não Funcionar

### Alternativa 1: Verificar Certificado no Servidor

O certificado pode não estar configurado corretamente. Verifique:

```bash
# No servidor, verificar certificado
openssl s_client -connect mail.innexar.app:993 -showcerts
```

### Alternativa 2: Usar Configuração Manual com SSL Desabilitado (Temporário)

**⚠️ NÃO RECOMENDADO, mas funciona:**

1. No Thunderbird, ao configurar a conta:
2. **Configuração Manual**
3. **IMAP:**
   - Servidor: `mail.innexar.app`
   - Porta: `993`
   - **Segurança: Nenhuma** (temporário, apenas para testar)
4. Configure e teste
5. Depois volte e configure SSL corretamente

---

## 🔧 Verificar Certificado no Mailcow

### Verificar se o Certificado Está Configurado:

```bash
cd /projetos/mailcow
docker compose logs acme-mailcow | grep -i certificate
```

### Reiniciar Serviços de Certificado:

```bash
cd /projetos/mailcow
docker compose restart acme-mailcow
docker compose restart nginx-mailcow
```

---

## ✅ Solução Permanente: Configurar Certificado Válido

### Opção 1: Usar Let's Encrypt (Recomendado)

O Mailcow já deve estar usando Let's Encrypt. Verifique:

1. Acesse: https://mail.innexar.app
2. Verifique se o certificado é válido no navegador
3. Se estiver válido no navegador, o Thunderbird também deve aceitar

### Opção 2: Importar Certificado no Thunderbird

1. Exporte o certificado do servidor
2. No Thunderbird: **Editar** → **Preferências** → **Privacidade e Segurança** → **Certificados** → **Ver Certificados**
3. Importe o certificado

---

## 🎯 Passo a Passo Rápido

**Para resolver AGORA:**

1. ✅ Clique em **"Get Certificate"**
2. ✅ Aguarde carregar
3. ✅ Clique em **"View..."** (se habilitado)
4. ✅ Verifique se é para `mail.innexar.app`
5. ✅ Clique em **"Confirm Security Exception"**
6. ✅ Pronto! A conta será configurada

---

## 💡 Por que Isso Acontece?

- Certificados Let's Encrypt podem não estar totalmente confiáveis em alguns clientes
- Certificados auto-assinados sempre geram este aviso
- É seguro aceitar se você confia no servidor

---

## ✅ Depois de Aceitar

Após aceitar a exceção:
- ✅ A conta será configurada
- ✅ O certificado será aceito permanentemente
- ✅ Você não verá mais este aviso para esta conta
- ✅ Pode repetir para as outras contas (ou aceitar uma vez para todas)

---

## 🚀 Dica

Se você aceitar a exceção para `mail.innexar.app:993`, o Thunderbird pode aplicar para todas as contas que usam o mesmo servidor!

**Tente clicar em "Get Certificate" e depois "Confirm Security Exception"!** ✅

