# 📧 Configuração do Mailcow - Servidor de Email

## 📋 Pré-requisitos

- Docker e Docker Compose instalados
- Portas disponíveis: 25, 80, 443, 465, 587, 993, 995, 4190
- Domínio configurado com DNS apontando para o servidor

## 🚀 Passo a Passo de Instalação

### 1. Gerar Configuração Inicial

Execute o script de geração de configuração:

```bash
cd /projetos/mailcow
./generate_config.sh
```

O script irá perguntar:
- **Hostname**: O domínio do seu servidor de email (ex: `mail.innexar.app`)
- **Timezone**: Fuso horário (ex: `America/Sao_Paulo`)

### 2. Configurar DNS

Após gerar a configuração, você precisará configurar os seguintes registros DNS:

#### Registros A/AAAA
- `mail.innexar.app` → IP do servidor
- `autodiscover.innexar.app` → IP do servidor
- `autoconfig.innexar.app` → IP do servidor

#### Registros MX
- `innexar.app` → `mail.innexar.app` (prioridade 10)

#### Registros TXT (SPF)
- `innexar.app` → `v=spf1 mx a:mail.innexar.app ~all`

#### Registros CNAME
- `smtp.innexar.app` → `mail.innexar.app`
- `imap.innexar.app` → `mail.innexar.app`
- `pop3.innexar.app` → `mail.innexar.app`

### 3. Iniciar o Mailcow

```bash
docker compose pull
docker compose up -d
```

### 4. Acessar o Painel

Após alguns minutos, acesse:
- **URL**: `https://mail.innexar.app`
- **Usuário padrão**: `admin`
- **Senha**: Verificar no arquivo `mailcow.conf` (campo `MAILCOW_PASS`)

### 5. Configurar Domínio

1. Acesse o painel do Mailcow
2. Vá em **Configuration** → **Mail Setup**
3. Adicione o domínio `innexar.app`
4. Configure os registros DNS conforme mostrado acima

### 6. Criar Contas de Email

1. No painel, vá em **Configuration** → **Mailboxes**
2. Clique em **Add mailbox**
3. Crie as contas necessárias:
   - `comercial@innexar.app`
   - `contato@innexar.app`
   - etc.

### 7. Configurar no Site Innexar

Após configurar o Mailcow, atualize as variáveis de ambiente no site:

```env
SMTP_HOST=mail.innexar.app
SMTP_PORT=587
SMTP_SECURE=false
SMTP_USER=comercial@innexar.app
SMTP_PASSWORD=sua_senha_aqui
SMTP_FROM_EMAIL=comercial@innexar.app
CONTACT_RECIPIENT_EMAIL=comercial@innexar.app
```

## 🔒 Segurança

- Certificados SSL são gerados automaticamente via Let's Encrypt
- Configure firewall para permitir apenas as portas necessárias
- Use senhas fortes para todas as contas
- Mantenha o Mailcow atualizado regularmente

## 📚 Documentação Oficial

- Site: https://mailcow.github.io/mailcow-dockerized-docs/
- GitHub: https://github.com/mailcow/mailcow-dockerized

## 🔧 Comandos Úteis

```bash
# Ver logs
docker compose logs -f

# Parar serviços
docker compose down

# Reiniciar serviços
docker compose restart

# Atualizar Mailcow
./update.sh

# Ver status
docker compose ps
```

