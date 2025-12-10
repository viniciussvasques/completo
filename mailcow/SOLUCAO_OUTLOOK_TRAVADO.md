# ⚡ Solução Rápida: Outlook Travado em "Waiting for your email provider..."

## ✅ Boa Notícia

A conta `comercial@innexar.app` **EXISTE** e está **ATIVA** no Mailcow!

O problema é que o Outlook está tentando usar **autodiscover** e está travando.

---

## 🚀 Solução: Configurar Manualmente

### Passo 1: Cancelar a Configuração Automática

1. **Feche a janela** que está travada (clique no **X** no canto superior direito)

### Passo 2: Configurar Manualmente

1. No Outlook, vá em: **Arquivo** → **Configurações da Conta** → **Configurações da Conta**

2. Clique em **Novo...**

3. Selecione: **"Configuração manual ou tipos de servidor adicionais"**

4. Clique em **Avançar**

5. Selecione: **"POP ou IMAP"**

6. Clique em **Avançar**

7. **Preencha EXATAMENTE assim:**

   **Informações do Usuário:**
   - **Nome:** Comercial Innexar
   - **Endereço de email:** `comercial@innexar.app`

   **Informações do Servidor:**
   - **Tipo de conta:** IMAP
   - **Servidor de entrada:** `mail.innexar.app`
   - **Servidor de saída (SMTP):** `mail.innexar.app`

   **Informações de Logon:**
   - **Nome de usuário:** `comercial@innexar.app` ⚠️ **EMAIL COMPLETO!**
   - **Senha:** (a senha que você definiu no Mailcow)

8. **Clique em:** "Mais Configurações..."

9. **Aba "Servidor de Saída":**
   - ☑ Marque **"Meu servidor de saída (SMTP) requer autenticação"**
   - Selecione **"Usar as mesmas configurações do meu servidor de correio de entrada"**

10. **Aba "Avançado":**
    - **Servidor de entrada (IMAP):** `993`
    - **Usar o seguinte tipo de conexão criptografada:** SSL/TLS
    - **Servidor de saída (SMTP):** `587`
    - **Usar o seguinte tipo de conexão criptografada:** STARTTLS

11. **Clique em:** "Testar Configurações da Conta"

12. Se tudo estiver OK, clique em **Fechar** → **Avançar** → **Concluir**

---

## 🔑 Verificar/Redefinir Senha

Se não souber a senha ou ela não funcionar:

1. Acesse: https://mail.innexar.app
2. Faça login como `admin`
3. Vá em **Configuration** → **Mailboxes**
4. Encontre `comercial@innexar.app`
5. Clique em **Edit**
6. Redefina a senha
7. **Anote a senha!**
8. Use essa senha no Outlook

---

## ⚠️ Problemas Comuns

### Erro: "Não foi possível conectar ao servidor"

**Solução:**
- Verifique se está usando `mail.innexar.app` (não `mail.innexar.com` ou outro)
- Verifique se as portas estão corretas: `993` (IMAP) e `587` (SMTP)

### Erro: "Autenticação falhou"

**Solução:**
- Verifique se está usando o email **completo** como usuário: `comercial@innexar.app`
- Verifique se a senha está correta
- Redefina a senha no Mailcow e tente novamente

### Erro: "Certificado SSL inválido"

**Solução:**
- Clique em **Aceitar** ou **Continuar** quando aparecer o aviso
- O certificado é válido, apenas precisa ser aceito

---

## 📋 Resumo das Configurações

**IMAP (Receber):**
- Servidor: `mail.innexar.app`
- Porta: `993`
- Criptografia: SSL/TLS
- Usuário: `comercial@innexar.app` (email completo!)

**SMTP (Enviar):**
- Servidor: `mail.innexar.app`
- Porta: `587`
- Criptografia: STARTTLS
- Autenticação: Sim (mesmas credenciais)

---

## ✅ Próximos Passos

1. ✅ Feche a janela travada
2. ✅ Configure manualmente (não use autodiscover)
3. ✅ Use as configurações exatas acima
4. ✅ Teste a conexão

**Deve funcionar agora!** 🎉

---

**Última atualização:** Dezembro 2024





