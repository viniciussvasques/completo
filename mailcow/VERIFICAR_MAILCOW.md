# ✅ Verificação do Mailcow

Este guia ajuda a verificar se o Mailcow está configurado corretamente antes de configurar o Outlook.

---

## 🔍 Verificações Básicas

### 1. Verificar se o Mailcow está rodando

```bash
cd /projetos/mailcow
docker compose ps
```

**Status esperado:** Todos os containers devem estar com status `Up` (alguns podem mostrar `Up X days`).

### 2. Verificar Portas Abertas

```bash
# Verificar IMAP (993)
nc -zv mail.innexar.app 993

# Verificar SMTP (587)
nc -zv mail.innexar.app 587

# Verificar SMTP SSL (465)
nc -zv mail.innexar.app 465
```

**Status esperado:** Todas as portas devem estar `open`.

### 3. Verificar Acesso ao Painel Web

Acesse: **https://mail.innexar.app**

- **Usuário:** `admin`
- **Senha:** Verificar no arquivo `mailcow.conf` (campo `MAILCOW_PASS`)

Se não conseguir acessar, verifique:
- Certificado SSL válido
- Firewall não bloqueando portas 80/443
- Traefik configurado corretamente (se estiver usando)

---

## 📧 Verificar Contas de Email

### Via Painel Web

1. Acesse: **https://mail.innexar.app**
2. Faça login como `admin`
3. Vá em **Configuration** → **Mailboxes**
4. Verifique se as contas estão listadas e ativas

### Via Linha de Comando

```bash
cd /projetos/mailcow

# Listar contas via API (requer API key)
curl -k -X GET "https://mail.innexar.app/api/v1/get/mailbox/all" \
  -u admin:moohoo \
  -H "Content-Type: application/json"
```

---

## 🌐 Verificar DNS

### Verificar Registros DNS

```bash
# Verificar registro A
dig +short mail.innexar.app

# Verificar registro MX
dig +short MX innexar.app

# Verificar registro SPF
dig +short TXT innexar.app | grep spf

# Verificar autodiscover
dig +short autodiscover.innexar.app
```

**Valores esperados:**
- `mail.innexar.app` → IP do servidor (ex: `38.100.203.70`)
- `innexar.app MX` → `10 mail.innexar.app`
- `innexar.app TXT` → Deve conter `v=spf1`
- `autodiscover.innexar.app` → IP do servidor

---

## 🔐 Verificar Certificados SSL

### Verificar Certificado do Mailcow

```bash
# Verificar certificado
openssl s_client -connect mail.innexar.app:993 -showcerts < /dev/null 2>/dev/null | openssl x509 -noout -dates -subject
```

**Status esperado:** Certificado válido e não expirado.

---

## 📨 Testar Envio/Recebimento

### Testar SMTP (Envio)

```bash
# Testar conexão SMTP
telnet mail.innexar.app 587
# Ou
openssl s_client -connect mail.innexar.app:587 -starttls smtp
```

### Testar IMAP (Recebimento)

```bash
# Testar conexão IMAP
openssl s_client -connect mail.innexar.app:993
```

Após conectar, você pode testar comandos IMAP básicos:
```
a1 LOGIN email@innexar.app senha
a2 LIST "" "*"
a3 LOGOUT
```

---

## 🐛 Verificar Logs de Erros

### Verificar Logs do Postfix (SMTP)

```bash
cd /projetos/mailcow
docker compose logs --tail=100 postfix-mailcow | grep -i "error\|fatal\|reject"
```

### Verificar Logs do Dovecot (IMAP)

```bash
cd /projetos/mailcow
docker compose logs --tail=100 dovecot-mailcow | grep -i "error\|fatal\|auth"
```

### Verificar Logs Gerais

```bash
cd /projetos/mailcow
docker compose logs --tail=50 | grep -i "error\|warn" | tail -20
```

---

## ✅ Checklist de Verificação

Antes de configurar o Outlook, verifique:

- [ ] Todos os containers do Mailcow estão rodando
- [ ] Portas 993 (IMAP) e 587 (SMTP) estão acessíveis
- [ ] Painel web do Mailcow está acessível
- [ ] Contas de email foram criadas
- [ ] DNS está configurado corretamente (MX, SPF, A)
- [ ] Certificado SSL está válido
- [ ] Não há erros críticos nos logs
- [ ] Teste de conexão SMTP funciona
- [ ] Teste de conexão IMAP funciona

---

## 🆘 Problemas Comuns

### Container não inicia

```bash
# Verificar logs do container específico
docker compose logs nome-do-container

# Reiniciar container
docker compose restart nome-do-container

# Reiniciar todo o Mailcow
docker compose restart
```

### Portas não acessíveis

1. Verificar firewall:
```bash
# Verificar se portas estão abertas
sudo ufw status
# ou
sudo iptables -L -n | grep 993
sudo iptables -L -n | grep 587
```

2. Verificar se serviços estão escutando:
```bash
sudo netstat -tlnp | grep 993
sudo netstat -tlnp | grep 587
```

### Erro de autenticação

1. Verificar se a conta existe no Mailcow
2. Verificar se a senha está correta
3. Verificar logs do Dovecot para detalhes do erro

### Certificado SSL inválido

1. Verificar se o ACME está rodando:
```bash
docker compose ps acme-mailcow
```

2. Verificar logs do ACME:
```bash
docker compose logs acme-mailcow
```

3. Forçar renovação (se necessário):
```bash
docker compose restart acme-mailcow
```

---

## 📊 Status do Sistema

Para verificar o status completo do Mailcow:

```bash
cd /projetos/mailcow

# Status dos containers
docker compose ps

# Uso de recursos
docker stats --no-stream

# Espaço em disco
df -h
```

---

## 🎯 Próximos Passos

Após verificar que tudo está funcionando:

1. ✅ Configure o Outlook seguindo o guia: `CONFIGURAR_OUTLOOK.md`
2. ✅ Teste envio e recebimento de emails
3. ✅ Configure autodiscover (opcional, mas recomendado)
4. ✅ Configure regras de firewall se necessário

---

**Última atualização:** Dezembro 2024





