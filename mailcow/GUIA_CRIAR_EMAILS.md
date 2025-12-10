# 📧 Guia: Criar Contas de Email no Mailcow

## ✅ Sim, você pode criar contas de email automaticamente por script!

Foram criados 2 scripts para facilitar a criação de contas de email:

1. **`criar_email.sh`** - Criar uma conta por vez (interativo)
2. **`criar_emails_multiplos.sh`** - Criar múltiplas contas (interativo ou CSV)

---

## 🔐 Passo 1: Obter API Key do Mailcow

Antes de usar os scripts, você precisa criar uma API Key:

1. Acesse: **https://mail.innexar.app**
2. Faça login como **administrador**
3. Vá em: **Configuration** → **Access** → **Edit administrator details** → **API**
4. Clique em **"Create API Key"**
5. Escolha: **Read-Write** (para poder criar contas)
6. **Adicione seu IP à whitelist** (importante!)
7. **Copie a API Key** (será mostrada apenas uma vez!)

---

## 📝 Método 1: Criar Uma Conta (Script Simples)

### Executar:
```bash
cd /projetos/mailcow
./criar_email.sh
```

### O script irá pedir:
- API Key do Mailcow
- Nome do usuário (ex: `comercial`, `contato`)
- Nome completo (ex: `Comercial Innexar`)
- Senha (mínimo 8 caracteres)
- Quota em MB (padrão: 3072MB)

### Exemplo:
```
Nome do usuário: comercial
Nome completo: Comercial Innexar
Senha: ********
Quota: 3072
```

**Resultado:** `comercial@innexar.app` criado!

---

## 📋 Método 2: Criar Múltiplas Contas

### Opção A: Modo Interativo

```bash
cd /projetos/mailcow
./criar_emails_multiplos.sh
```

Escolha opção **1** e crie contas uma por uma. Digite `sair` quando terminar.

### Opção B: Modo CSV (Lote)

1. Crie um arquivo CSV com as contas:

```csv
local_part,nome_completo,senha,quota
comercial,Comercial Innexar,senha123,3072
contato,Contato Innexar,senha456,3072
suporte,Suporte Innexar,senha789,5120
```

2. Salve como `emails.csv`

3. Execute:
```bash
cd /projetos/mailcow
./criar_emails_multiplos.sh
```

4. Escolha opção **2** e informe o caminho do arquivo CSV

---

## 📊 Exemplo de Arquivo CSV

Crie um arquivo `emails.csv`:

```csv
comercial,Comercial Innexar,MinhaSenh@123,3072
contato,Contato Innexar,OutraSenh@456,3072
suporte,Suporte Técnico,Suporte@789,5120
vendas,Vendas Innexar,Vendas@2024,3072
```

**Formato:**
- Coluna 1: `local_part` (parte antes do @)
- Coluna 2: `nome_completo`
- Coluna 3: `senha`
- Coluna 4: `quota` em MB (opcional, padrão 3072)

---

## ✅ Verificar Contas Criadas

### Via Web Interface:
1. Acesse: https://mail.innexar.app
2. Vá em: **Configuration** → **Mailboxes**
3. Todas as contas criadas aparecerão na lista

### Via API:
```bash
curl -X GET "https://mail.innexar.app/api/v1/get/mailbox/all" \
  -H "X-API-Key: SUA_API_KEY" | jq '.'
```

---

## 🔧 Configurações para Cliente de Email

Após criar a conta, use estas configurações:

### IMAP (Receber Email):
- **Servidor:** `mail.innexar.app`
- **Porta:** `993`
- **Segurança:** SSL/TLS
- **Usuário:** `email@innexar.app`
- **Senha:** (a senha que você definiu)

### SMTP (Enviar Email):
- **Servidor:** `mail.innexar.app`
- **Porta:** `587` (STARTTLS) ou `465` (SSL/TLS)
- **Segurança:** STARTTLS ou SSL/TLS
- **Usuário:** `email@innexar.app`
- **Senha:** (a senha que você definiu)

### Webmail:
- **URL:** https://mail.innexar.app
- Use as mesmas credenciais

---

## 🆘 Troubleshooting

### Erro: "authentication failed"
- Verifique se a API Key está correta
- Verifique se seu IP está na whitelist
- Tente criar uma nova API Key

### Erro: "domain not found"
- Verifique se o domínio `innexar.app` está configurado no Mailcow
- Acesse: Configuration → Mail Setup → Domains

### Erro: "mailbox already exists"
- A conta já existe
- Use outro nome de usuário ou delete a conta existente

### Erro: "quota exceeded"
- O domínio atingiu o limite de quota
- Aumente a quota do domínio ou reduza a quota da conta

---

## 📚 Comandos Úteis

### Listar todas as contas:
```bash
curl -X GET "https://mail.innexar.app/api/v1/get/mailbox/all" \
  -H "X-API-Key: SUA_API_KEY" | jq '.[] | .username'
```

### Deletar uma conta:
```bash
curl -X POST "https://mail.innexar.app/api/v1/delete/mailbox" \
  -H "X-API-Key: SUA_API_KEY" \
  -H "Content-Type: application/json" \
  --data '{"items": ["email@innexar.app"]}'
```

### Alterar senha:
```bash
curl -X POST "https://mail.innexar.app/api/v1/edit/mailbox" \
  -H "X-API-Key: SUA_API_KEY" \
  -H "Content-Type: application/json" \
  --data '{
    "items": ["email@innexar.app"],
    "attr": {
      "password": "NovaSenha123",
      "password2": "NovaSenha123"
    }
  }'
```

---

## 🎯 Resumo

1. ✅ Obtenha a API Key no Mailcow
2. ✅ Execute `./criar_email.sh` para uma conta
3. ✅ Ou execute `./criar_emails_multiplos.sh` para múltiplas contas
4. ✅ Configure o cliente de email com as credenciais

**Pronto! Suas contas de email estarão funcionando! 🎉**

