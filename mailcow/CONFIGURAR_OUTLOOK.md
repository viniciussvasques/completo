# 📧 Configurar Contas de Email no Outlook

## ✅ Sim, você pode configurar todas as contas no Outlook!

Este guia mostra como configurar todas as contas de email criadas no Microsoft Outlook.

---

## ⚠️ ANTES DE COMEÇAR - Verificar Mailcow

**IMPORTANTE:** Antes de configurar o Outlook, verifique se o Mailcow está funcionando corretamente.

### Verificação Rápida:

1. **Verificar se o Mailcow está rodando:**
   ```bash
   cd /projetos/mailcow
   docker compose ps
   ```
   Todos os containers devem estar com status `Up`.

2. **Verificar portas acessíveis:**
   ```bash
   nc -zv mail.innexar.app 993  # IMAP
   nc -zv mail.innexar.app 587  # SMTP
   ```
   Ambas devem retornar `open`.

3. **Acessar painel do Mailcow:**
   - URL: **https://mail.innexar.app**
   - Usuário: `admin`
   - Senha: Verificar no arquivo `mailcow.conf`

4. **Verificar se as contas de email existem:**
   - No painel do Mailcow, vá em **Configuration** → **Mailboxes**
   - Verifique se as contas que você quer configurar estão listadas

📖 **Para verificação completa, consulte:** `VERIFICAR_MAILCOW.md`

---

## 📋 Informações de Configuração

### Servidores:
- **Servidor IMAP (Receber):** `mail.innexar.app`
- **Porta IMAP:** `993`
- **Segurança IMAP:** SSL/TLS
- **Servidor SMTP (Enviar):** `mail.innexar.app`
- **Porta SMTP:** `587` (STARTTLS) ou `465` (SSL/TLS)
- **Segurança SMTP:** STARTTLS ou SSL/TLS

### Credenciais:
- **Senha padrão:** `Dhv@787475`
- **Usuário:** `email@dominio.com` (use o email completo)

---

## 🖥️ Outlook Desktop (Windows/Mac)

### Método 1: Adicionar Conta Manualmente

#### Passo 1: Abrir Configurações de Conta
1. Abra o **Microsoft Outlook**
2. Vá em **Arquivo** → **Configurações da Conta** → **Configurações da Conta**
3. Clique em **Novo...**

#### Passo 2: Configurar Manualmente
1. Selecione **Configuração manual ou tipos de servidor adicionais**
2. Clique em **Avançar**
3. Selecione **POP ou IMAP**
4. Clique em **Avançar**

#### Passo 3: Preencher Dados da Conta
**Informações do Usuário:**
- **Nome:** (seu nome ou nome da conta)
- **Endereço de email:** `info@innexar.app` (ou outro email)

**Informações do Servidor:**
- **Tipo de conta:** IMAP
- **Servidor de entrada:** `mail.innexar.app`
- **Servidor de saída (SMTP):** `mail.innexar.app`

**Informações de Logon:**
- **Nome de usuário:** `info@innexar.app` (email completo)
- **Senha:** `Dhv@787475`

#### Passo 4: Configurações Avançadas
Clique em **Mais Configurações...**

**Aba "Servidor de Saída":**
- ☑ Marque **"Meu servidor de saída (SMTP) requer autenticação"**
- Selecione **"Usar as mesmas configurações do meu servidor de correio de entrada"**

**Aba "Avançado":**
- **Servidor de entrada (IMAP):** `993`
- **Usar o seguinte tipo de conexão criptografada:** SSL/TLS
- **Servidor de saída (SMTP):** `587`
- **Usar o seguinte tipo de conexão criptografada:** STARTTLS

#### Passo 5: Testar e Salvar
1. Clique em **Testar Configurações da Conta**
2. Aguarde os testes completarem
3. Se tudo estiver OK, clique em **Fechar**
4. Clique em **Avançar** → **Concluir**

---

### Método 2: Adicionar Múltiplas Contas

Repita o processo acima para cada conta de email:

**Contas para innexar.app:**
- info@innexar.app
- contact@innexar.app
- commercial@innexar.app
- sales@innexar.app
- support@innexar.app
- admin@innexar.app
- noreply@innexar.app
- marketing@innexar.app
- finance@innexar.app

**Contas para mecanica365.com:**
- info@mecanica365.com
- contato@mecanica365.com
- comercial@mecanica365.com
- vendas@mecanica365.com
- suporte@mecanica365.com
- admin@mecanica365.com
- noreply@mecanica365.com
- marketing@mecanica365.com
- financeiro@mecanica365.com

---

## 🌐 Outlook Web (outlook.com)

### Passo 1: Adicionar Conta Externa
1. Acesse: https://outlook.com
2. Clique no ícone de **Configurações** (⚙️) no canto superior direito
3. Vá em **Exibir todas as configurações do Outlook**
4. Clique em **Email** → **Sincronização de email**
5. Clique em **Adicionar conta**

### Passo 2: Configurar
1. Selecione **IMAP**
2. Preencha:
   - **Email:** `info@innexar.app`
   - **Senha:** `Dhv@787475`
   - **Servidor IMAP:** `mail.innexar.app`
   - **Porta:** `993`
   - **Criptografia:** SSL/TLS
   - **Servidor SMTP:** `mail.innexar.app`
   - **Porta:** `587`
   - **Criptografia:** STARTTLS
3. Clique em **Adicionar conta**

---

## 📱 Outlook Mobile (Android/iOS)

### Android:
1. Abra o app **Outlook**
2. Toque no menu (☰) → **Configurações**
3. Toque em **Adicionar conta** → **Adicionar conta de email**
4. Digite o email: `info@innexar.app`
5. Digite a senha: `Dhv@787475`
6. Toque em **Configuração manual**
7. Selecione **IMAP**
8. Preencha:
   - **Servidor de entrada:** `mail.innexar.app`
   - **Porta:** `993`
   - **Segurança:** SSL/TLS
   - **Servidor de saída:** `mail.innexar.app`
   - **Porta:** `587`
   - **Segurança:** STARTTLS
9. Toque em **Concluir**

### iOS (iPhone/iPad):
1. Abra **Configurações** → **Mail** → **Contas**
2. Toque em **Adicionar Conta** → **Outro**
3. Toque em **Adicionar Conta de Email**
4. Preencha:
   - **Nome:** (seu nome)
   - **Email:** `info@innexar.app`
   - **Senha:** `Dhv@787475`
   - **Descrição:** (opcional)
5. Toque em **Avançar**
6. Selecione **IMAP**
7. Preencha:
   - **Servidor de Entrada:**
     - **Nome do host:** `mail.innexar.app`
     - **Nome de usuário:** `info@innexar.app`
     - **Senha:** `Dhv@787475`
   - **Servidor de Saída:**
     - **Nome do host:** `mail.innexar.app`
     - **Nome de usuário:** `info@innexar.app`
     - **Senha:** `Dhv@787475`
8. Toque em **Avançar** → **Salvar**

---

## 🔧 Configurações Avançadas

### Para Contas que Enviam Muitos Emails (noreply):

Se você configurar contas como `noreply@innexar.app`, pode ser útil:
- **Não sincronizar pastas** (economiza espaço)
- **Não baixar anexos automaticamente**
- **Manter apenas emails recentes** (últimos 30 dias)

### Configurações de Sincronização:

No Outlook Desktop:
1. Clique com botão direito na conta
2. **Propriedades** → **Avançado**
3. Configure:
   - **Limite de itens na pasta:** 1000 (ou conforme necessário)
   - **Sincronizar apenas últimos X dias:** 30 dias

---

## 📊 Resumo das Contas

### innexar.app (9 contas):
```
info@innexar.app
contact@innexar.app
commercial@innexar.app
sales@innexar.app
support@innexar.app
admin@innexar.app
noreply@innexar.app
marketing@innexar.app
finance@innexar.app
```

### mecanica365.com (9 contas):
```
info@mecanica365.com
contato@mecanica365.com
comercial@mecanica365.com
vendas@mecanica365.com
suporte@mecanica365.com
admin@mecanica365.com
noreply@mecanica365.com
marketing@mecanica365.com
financeiro@mecanica365.com
```

**Senha para todas:** `Dhv@787475`

---

## 🆘 Troubleshooting

### Erro: "Não foi possível conectar ao servidor"
- Verifique se o servidor está correto: `mail.innexar.app`
- Verifique se as portas estão corretas: `993` (IMAP) e `587` (SMTP)
- Verifique se o firewall não está bloqueando

### Erro: "Autenticação falhou"
- Verifique se o email está completo: `email@dominio.com`
- Verifique se a senha está correta: `Dhv@787475`
- Tente gerar uma nova senha no Mailcow

### Erro: "Certificado SSL inválido"
- Isso pode acontecer se o certificado não for reconhecido
- No Outlook, você pode aceitar o certificado quando solicitado
- Ou configure para ignorar erros de certificado (menos seguro)
- **Verificar certificado no servidor:**
  ```bash
  openssl s_client -connect mail.innexar.app:993 -showcerts < /dev/null 2>/dev/null | openssl x509 -noout -dates
  ```

### Erro: "Não foi possível encontrar o servidor"
- Verifique se o DNS está configurado corretamente:
  ```bash
  dig +short mail.innexar.app
  ```
- Verifique se o firewall não está bloqueando as portas
- Teste a conectividade:
  ```bash
  telnet mail.innexar.app 993
  telnet mail.innexar.app 587
  ```

### Emails não aparecem
- Verifique se a sincronização está ativa
- Aguarde alguns minutos para sincronização inicial
- Clique em **Enviar/Receber** manualmente

---

## 💡 Dicas

1. **Organize por pastas:** Crie pastas para cada conta no Outlook
2. **Use regras:** Configure regras para organizar emails automaticamente
3. **Sincronização:** Configure sincronização automática para manter emails atualizados
4. **Backup:** Configure backup automático das contas importantes

---

## ✅ Checklist de Configuração

Para cada conta:
- [ ] Servidor IMAP configurado: `mail.innexar.app:993`
- [ ] Servidor SMTP configurado: `mail.innexar.app:587`
- [ ] SSL/TLS habilitado
- [ ] Autenticação configurada
- [ ] Teste de envio/recebimento funcionando
- [ ] Sincronização ativa

---

## 🎯 Resumo Rápido

**Para todas as contas:**
- **IMAP:** `mail.innexar.app:993` (SSL/TLS)
- **SMTP:** `mail.innexar.app:587` (STARTTLS)
- **Usuário:** `email@dominio.com` (completo)
- **Senha:** `Dhv@787475`

**Pronto! Todas as contas podem ser configuradas no Outlook! 🎉**

---

## 🔍 Verificação Pós-Configuração

Após configurar uma conta no Outlook, teste:

1. **Enviar um email de teste:**
   - Compose um novo email
   - Envie para você mesmo ou para outro email
   - Verifique se o email foi enviado com sucesso

2. **Receber emails:**
   - Clique em **Enviar/Receber** (F9)
   - Aguarde a sincronização
   - Verifique se os emails aparecem na caixa de entrada

3. **Verificar logs (se houver problemas):**
   ```bash
   cd /projetos/mailcow
   docker compose logs --tail=50 postfix-mailcow | grep seu-email@innexar.app
   docker compose logs --tail=50 dovecot-mailcow | grep seu-email@innexar.app
   ```

---

## 📞 Suporte

Se encontrar problemas:

1. ✅ Verifique o guia: `VERIFICAR_MAILCOW.md`
2. ✅ Verifique os logs do Mailcow
3. ✅ Teste a conectividade das portas
4. ✅ Verifique se a conta existe no Mailcow
5. ✅ Verifique se a senha está correta

**Última atualização:** Dezembro 2024

