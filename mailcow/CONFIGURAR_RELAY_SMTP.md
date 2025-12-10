# 📧 Configurar Relay SMTP no Mailcow

## 🎯 Objetivo

Configurar um relay SMTP externo para que emails enviados para clientes externos (Gmail, etc.) sejam entregues corretamente, mesmo sem PTR record configurado.

## 🚀 Passo a Passo - SendGrid (Gratuito)

### 1. Criar Conta no SendGrid

1. Acesse: **https://signup.sendgrid.com/**
2. Crie uma conta gratuita
3. Verifique seu email
4. Complete o cadastro

### 2. Criar API Key

1. Após fazer login, vá em **Settings** → **API Keys**
2. Clique em **Create API Key**
3. Escolha **Full Access** ou **Restricted Access** (com permissão de Mail Send)
4. **COPIE A CHAVE** (começa com `SG.`)
   - ⚠️ Você só verá uma vez!

### 3. Configurar no Mailcow

#### Opção A: Via Interface Web (Recomendado)

1. Acesse: **https://mail.innexar.app**
2. Faça login como admin
3. Vá em **Configuration** → **Routing** (aba "Roteamento")
4. Na seção **"Add Relay Transport"**, preencha:
   - **Host:** `smtp.sendgrid.net:587`
   - **Username:** `apikey`
   - **Password:** `SUA_API_KEY_AQUI` (a chave que você copiou)
5. Clique em **Add**
6. Teste a conexão (opcional)

#### Opção B: Via API (Automático)

Execute o script abaixo (substitua `SUA_API_KEY` e `MAILCOW_API_KEY`):

```bash
cd /projetos/mailcow

# Substitua pelos valores corretos
SENDGRID_API_KEY="SG.sua_chave_aqui"
MAILCOW_API_KEY="sua_api_key_do_mailcow"

curl -X POST "https://mail.innexar.app/api/v1/add/relayhost" \
  -H "X-API-Key: ${MAILCOW_API_KEY}" \
  -H "Content-Type: application/json" \
  -d "{
    \"hostname\": \"smtp.sendgrid.net:587\",
    \"username\": \"apikey\",
    \"password\": \"${SENDGRID_API_KEY}\"
  }"
```

### 4. Atribuir Relay ao Domínio

1. No Mailcow, vá em **Configuration** → **Mail Setup** → **Domains**
2. Clique em **Edit** no domínio `innexar.app`
3. No campo **"Relay Transport"**, selecione o relay que você criou
4. Clique em **Save**

### 5. Atualizar SPF Record

Adicione o SendGrid ao seu registro SPF no Cloudflare:

**Antes:**
```
v=spf1 mx a:mail.innexar.app ~all
```

**Depois:**
```
v=spf1 mx a:mail.innexar.app include:sendgrid.net ~all
```

## ✅ Verificar Funcionamento

1. Envie um email de teste do formulário do site
2. Verifique se o cliente recebeu
3. Verifique os logs do Mailcow:
   ```bash
   cd /projetos/mailcow
   docker compose logs postfix-mailcow --tail 50 | grep -i relay
   ```

## 🔄 Alternativas ao SendGrid

### Mailgun (Gratuito até 5.000 emails/mês)
- Host: `smtp.mailgun.org:587`
- Username: `postmaster@seu-dominio.mailgun.org`
- Password: (senha SMTP do Mailgun)

### Amazon SES (Gratuito até 62.000 emails/mês)
- Host: `email-smtp.REGION.amazonaws.com:587`
- Username: (IAM SMTP username)
- Password: (IAM SMTP password)

## 🆘 Troubleshooting

### Erro: "Authentication failed"
- Verifique se a API Key está correta
- Verifique se o username é `apikey` (para SendGrid)

### Emails ainda não chegam
- Verifique se o relay está ativo no Mailcow
- Verifique se o domínio está usando o relay
- Verifique os logs: `docker compose logs postfix-mailcow --tail 100`

### Relay não aparece na lista
- Aguarde alguns segundos e recarregue a página
- Verifique se não há erros nos logs do Mailcow

