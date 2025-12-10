# 🔧 Troubleshooting: Outlook Travado em "Waiting for your email provider..."

## 🎯 Problema

O Outlook está travado na tela "Waiting for your email provider..." ao tentar configurar `comercial@innexar.app`.

---

## ✅ Verificações Rápidas

### 1. Verificar se a Conta Existe

Acesse o painel do Mailcow:
- URL: https://mail.innexar.app
- Vá em **Configuration** → **Mailboxes**
- Verifique se `comercial@innexar.app` existe e está ativa

**Se não existir:**
1. Clique em **Add mailbox**
2. Crie a conta `comercial@innexar.app`
3. Defina uma senha forte
4. Anote a senha!

---

### 2. Verificar Configuração no Outlook

O Outlook pode estar tentando usar **autodiscover** automaticamente. Tente configurar **manualmente**:

#### Passo a Passo Manual:

1. **Feche a janela de configuração automática** (clique no X)

2. **Vá em:** Arquivo → Configurações da Conta → Configurações da Conta

3. **Clique em:** Novo...

4. **Selecione:** "Configuração manual ou tipos de servidor adicionais"

5. **Selecione:** "POP ou IMAP"

6. **Preencha:**
   - **Nome:** Comercial Innexar
   - **Endereço de email:** `comercial@innexar.app`
   - **Tipo de conta:** IMAP
   - **Servidor de entrada:** `mail.innexar.app`
   - **Servidor de saída (SMTP):** `mail.innexar.app`
   - **Nome de usuário:** `comercial@innexar.app` (email completo!)
   - **Senha:** (a senha que você definiu no Mailcow)

7. **Clique em:** "Mais Configurações..."

8. **Aba "Servidor de Saída":**
   - ☑ Marque **"Meu servidor de saída (SMTP) requer autenticação"**
   - Selecione **"Usar as mesmas configurações do meu servidor de correio de entrada"**

9. **Aba "Avançado":**
   - **Servidor de entrada (IMAP):** `993`
   - **Usar o seguinte tipo de conexão criptografada:** SSL/TLS
   - **Servidor de saída (SMTP):** `587`
   - **Usar o seguinte tipo de conexão criptografada:** STARTTLS

10. **Clique em:** "Testar Configurações da Conta"

---

### 3. Verificar Conectividade

Teste se consegue conectar ao servidor:

```bash
# No servidor, execute:
nc -zv mail.innexar.app 993
nc -zv mail.innexar.app 587
```

Ambos devem retornar `open`.

---

### 4. Verificar Firewall

Se você estiver tentando conectar de fora do servidor, verifique se o firewall não está bloqueando:

```bash
# No servidor, verifique:
sudo ufw status
# ou
sudo iptables -L -n | grep -E "993|587"
```

---

### 5. Verificar Logs em Tempo Real

Enquanto tenta conectar no Outlook, execute no servidor:

```bash
cd /projetos/mailcow
docker compose logs -f dovecot-mailcow | grep -i "comercial\|auth\|login"
```

Você deve ver tentativas de conexão quando o Outlook tentar conectar.

---

## 🔍 Problemas Comuns e Soluções

### Problema 1: Autodiscover não funciona

**Solução:** Configure manualmente (veja passo 2 acima)

### Problema 2: Senha incorreta

**Solução:**
1. Acesse o painel do Mailcow
2. Vá em **Configuration** → **Mailboxes**
3. Edite a conta `comercial@innexar.app`
4. Redefina a senha
5. Use a nova senha no Outlook

### Problema 3: Conta não existe

**Solução:**
1. Crie a conta no Mailcow
2. Tente configurar novamente no Outlook

### Problema 4: Certificado SSL não confiável

**Solução:**
1. No Outlook, quando aparecer o aviso de certificado
2. Clique em **Aceitar** ou **Continuar**
3. Ou configure para ignorar erros de certificado (menos seguro)

### Problema 5: Timeout/Timeout

**Solução:**
1. Verifique se o servidor está acessível: `ping mail.innexar.app`
2. Verifique se as portas estão abertas (veja passo 3)
3. Verifique se não há firewall bloqueando

---

## 🚀 Solução Rápida: Configuração Manual Completa

Se o autodiscover não funcionar, use estas configurações **exatas**:

### IMAP (Receber):
- **Servidor:** `mail.innexar.app`
- **Porta:** `993`
- **Criptografia:** SSL/TLS
- **Autenticação:** Senha normal
- **Usuário:** `comercial@innexar.app` (email completo!)

### SMTP (Enviar):
- **Servidor:** `mail.innexar.app`
- **Porta:** `587`
- **Criptografia:** STARTTLS
- **Autenticação:** Sim (mesmas credenciais do IMAP)
- **Usuário:** `comercial@innexar.app` (email completo!)

---

## 📞 Próximos Passos

1. ✅ Verifique se a conta existe no Mailcow
2. ✅ Configure manualmente no Outlook (não use autodiscover)
3. ✅ Use as configurações exatas acima
4. ✅ Teste a conexão

Se ainda não funcionar, me mostre os logs quando você tentar conectar!

---

**Última atualização:** Dezembro 2024





