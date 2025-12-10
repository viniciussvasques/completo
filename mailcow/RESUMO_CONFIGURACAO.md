# ✅ Configuração do Mailcow - Concluída

## 📋 Configuração Gerada

- **Hostname**: `mail.innexar.app`
- **Timezone**: `America/Sao_Paulo`
- **Arquivo de Config**: `mailcow.conf`

## 🔑 Credenciais de Acesso

A senha do admin foi gerada automaticamente. Para visualizar:

```bash
cd /projetos/mailcow
grep "^MAILCOW_PASS=" mailcow.conf
```

**Usuário padrão**: `admin`  
**URL de acesso**: `https://mail.innexar.app`

## 🚀 Próximos Passos

### 1. Configurar DNS

Antes de iniciar o Mailcow, configure os seguintes registros DNS:

#### Registros A/AAAA
```
mail.innexar.app          → IP do servidor
autodiscover.innexar.app  → IP do servidor
autoconfig.innexar.app    → IP do servidor
```

#### Registro MX
```
innexar.app  MX  10  mail.innexar.app
```

#### Registros TXT (SPF)
```
innexar.app  TXT  "v=spf1 mx a:mail.innexar.app ~all"
```

#### Registros CNAME (opcional)
```
smtp.innexar.app  →  mail.innexar.app
imap.innexar.app  →  mail.innexar.app
pop3.innexar.app  →  mail.innexar.app
```

### 2. Iniciar o Mailcow

Após configurar o DNS, execute:

```bash
cd /projetos/mailcow
docker compose pull
docker compose up -d
```

Isso pode levar alguns minutos para baixar todas as imagens.

### 3. Verificar Status

```bash
docker compose ps
docker compose logs -f
```

### 4. Acessar o Painel

Após alguns minutos, acesse:
- **URL**: `https://mail.innexar.app`
- **Usuário**: `admin`
- **Senha**: (verificar no arquivo `mailcow.conf`)

### 5. Configurar Domínio

1. Acesse o painel do Mailcow
2. Vá em **Configuration** → **Mail Setup**
3. Adicione o domínio `innexar.app`
4. O Mailcow irá gerar automaticamente os registros DNS necessários (DKIM, DMARC)

### 6. Criar Contas de Email

1. No painel, vá em **Configuration** → **Mailboxes**
2. Clique em **Add mailbox**
3. Crie as contas necessárias:
   - `comercial@innexar.app`
   - `contato@innexar.app`
   - etc.

### 7. Integrar com o Site

Após criar as contas, atualize as variáveis de ambiente no site Innexar:

```env
SMTP_HOST=mail.innexar.app
SMTP_PORT=587
SMTP_SECURE=false
SMTP_USER=comercial@innexar.app
SMTP_PASSWORD=sua_senha_aqui
SMTP_FROM_EMAIL=comercial@innexar.app
CONTACT_RECIPIENT_EMAIL=comercial@innexar.app
```

## ⚠️ Importante

- **Aguarde a propagação DNS** antes de iniciar o Mailcow (pode levar até 24h, mas geralmente é mais rápido)
- **Certificados SSL** serão gerados automaticamente via Let's Encrypt
- **Portas necessárias**: 25, 80, 443, 465, 587, 993, 995, 4190
- Mantenha o Mailcow atualizado regularmente

## 📚 Documentação

- Guia completo: `/projetos/mailcow/CONFIGURACAO.md`
- Documentação oficial: https://docs.mailcow.email/

