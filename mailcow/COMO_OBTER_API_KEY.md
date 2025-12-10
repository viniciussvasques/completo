# 🔐 Como Obter a API Key do Mailcow

## 📋 Passo a Passo Completo

### 1️⃣ Acessar o Mailcow

1. Abra seu navegador
2. Acesse: **https://mail.innexar.app**
3. Faça login com sua conta de **administrador**

---

### 2️⃣ Navegar até a Configuração de API

1. No menu superior, clique em **"Configuration"** (Configuração)
2. No menu lateral esquerdo, clique em **"Access"** (Acesso)
3. Clique em **"Edit administrator details"** (Editar detalhes do administrador)
4. Role a página até encontrar a seção **"API"**
5. Clique na seção **"API"** para expandir (pode estar colapsada)

---

### 3️⃣ Criar a API Key

1. Na seção API, você verá duas opções:
   - **Read-only API Key** (somente leitura)
   - **Read-write API Key** (leitura e escrita) ⭐ **USE ESTA!**

2. Clique em **"Create API Key"** na seção **Read-write API Key**

3. Uma nova API Key será gerada e exibida

---

### 4️⃣ ⚠️ IMPORTANTE: Copiar a API Key

**A API Key será mostrada apenas UMA VEZ!**

1. **COPIE IMEDIATAMENTE** a API Key completa
2. Cole em um local seguro (bloco de notas, gerenciador de senhas, etc.)
3. Se você fechar a janela sem copiar, precisará criar uma nova

---

### 5️⃣ Configurar Whitelist de IP

**IMPORTANTE:** Você precisa adicionar seu IP à whitelist para a API funcionar!

1. Na mesma seção API, encontre o campo **"API IP whitelist"**
2. Adicione o IP do servidor ou seu IP atual
3. Você pode adicionar múltiplos IPs separados por vírgula
4. Exemplo: `38.100.203.70, 192.168.1.100`
5. Clique em **"Save"** (Salvar)

---

### 6️⃣ Usar a API Key nos Scripts

Agora você pode usar a API Key nos scripts:

```bash
cd /projetos/mailcow
./criar_emails_empresa.sh
```

Quando o script pedir a API Key, cole a que você copiou.

---

## 📸 Localização Visual

```
Mailcow Dashboard
├── Configuration (menu superior)
│   └── Access (menu lateral)
│       └── Edit administrator details
│           └── API (seção colapsável)
│               ├── Read-only API Key
│               │   └── Create API Key
│               └── Read-write API Key ⭐
│                   └── Create API Key ← CLIQUE AQUI
│               └── API IP whitelist ← ADICIONE SEU IP AQUI
```

---

## 🔍 Verificar se Funcionou

Após criar a API Key, você pode testar:

```bash
curl -X GET "https://mail.innexar.app/api/v1/get/mailbox/all" \
  -H "X-API-Key: SUA_API_KEY_AQUI" | jq '.'
```

Se retornar uma lista de mailboxes, está funcionando! ✅

---

## 🆘 Problemas Comuns

### Erro: "authentication failed"
- Verifique se copiou a API Key completa
- Verifique se seu IP está na whitelist
- Tente criar uma nova API Key

### Erro: "IP not whitelisted"
- Adicione seu IP na seção "API IP whitelist"
- Aguarde alguns segundos após salvar
- Se estiver usando VPN, adicione o IP do VPN

### Não consigo encontrar a seção API
- Certifique-se de estar logado como **administrador**
- Role a página para baixo na seção "Edit administrator details"
- A seção API pode estar colapsada, clique para expandir

### API Key não funciona
- Verifique se criou a **Read-write API Key** (não a Read-only)
- Verifique se o IP está na whitelist
- Tente criar uma nova API Key

---

## 💡 Dica

**Guarde a API Key em local seguro!** Você precisará dela sempre que quiser usar os scripts de automação.

Se perder a API Key, você pode:
1. Criar uma nova (a antiga continuará funcionando)
2. Ou deletar a antiga e criar uma nova

---

## ✅ Resumo Rápido

1. Acesse: https://mail.innexar.app
2. Login como administrador
3. Configuration → Access → Edit administrator details
4. Expanda a seção **API**
5. Clique em **"Create API Key"** na seção **Read-write**
6. **COPIE** a API Key imediatamente
7. Adicione seu IP na **whitelist**
8. Use nos scripts! 🎉

