# 📋 Resumo: Configurar Outlook e Verificar Mailcow

## ✅ Status Atual do Mailcow

Baseado na verificação realizada:

- ✅ **18 containers rodando** corretamente
- ✅ **Portas abertas:** 993 (IMAP), 587 (SMTP), 465 (SMTP SSL), 143 (IMAP), 25 (SMTP)
- ✅ **Painel web acessível:** https://mail.innexar.app
- ✅ **DNS configurado:** MX, A, autodiscover
- ✅ **Certificado SSL válido** até Março 2026
- ⚠️ **Alguns erros nos logs** (geralmente tentativas de spam/bots - normal)

---

## 🚀 Próximos Passos

### 1. Verificar Mailcow (Já feito ✅)

Execute o script de verificação:
```bash
cd /projetos/mailcow
./verificar_mailcow.sh
```

Ou consulte o guia completo: `VERIFICAR_MAILCOW.md`

### 2. Configurar Outlook

Siga o guia passo a passo: `CONFIGURAR_OUTLOOK.md`

**Configurações principais:**
- **IMAP:** `mail.innexar.app:993` (SSL/TLS)
- **SMTP:** `mail.innexar.app:587` (STARTTLS)
- **Usuário:** `email@innexar.app` (email completo)
- **Senha:** Verificar no Mailcow ou usar a senha padrão

### 3. Testar Configuração

Após configurar no Outlook:
1. Envie um email de teste
2. Receba um email de teste
3. Verifique se a sincronização funciona

---

## 📧 Contas Disponíveis

### Domínio: innexar.app
- info@innexar.app
- contact@innexar.app
- commercial@innexar.app
- sales@innexar.app
- support@innexar.app
- admin@innexar.app
- noreply@innexar.app
- marketing@innexar.app
- finance@innexar.app

### Domínio: mecanica365.com
- info@mecanica365.com
- contato@mecanica365.com
- comercial@mecanica365.com
- vendas@mecanica365.com
- suporte@mecanica365.com
- admin@mecanica365.com
- noreply@mecanica365.com
- marketing@mecanica365.com
- financeiro@mecanica365.com

**Nota:** Verifique quais contas realmente existem no painel do Mailcow.

---

## 🔧 Comandos Úteis

### Verificar status do Mailcow
```bash
cd /projetos/mailcow
docker compose ps
```

### Ver logs em tempo real
```bash
docker compose logs -f
```

### Reiniciar Mailcow
```bash
docker compose restart
```

### Verificar portas
```bash
nc -zv mail.innexar.app 993
nc -zv mail.innexar.app 587
```

### Acessar painel do Mailcow
- URL: https://mail.innexar.app
- Usuário: `admin`
- Senha: Verificar em `mailcow.conf`

---

## 📚 Documentação

1. **VERIFICAR_MAILCOW.md** - Guia completo de verificação
2. **CONFIGURAR_OUTLOOK.md** - Guia passo a passo para configurar Outlook
3. **verificar_mailcow.sh** - Script automático de verificação

---

## 🆘 Problemas?

1. Execute o script de verificação: `./verificar_mailcow.sh`
2. Consulte os logs: `docker compose logs --tail=100`
3. Verifique o guia de troubleshooting em `CONFIGURAR_OUTLOOK.md`
4. Verifique o guia de verificação em `VERIFICAR_MAILCOW.md`

---

**Última atualização:** Dezembro 2024





