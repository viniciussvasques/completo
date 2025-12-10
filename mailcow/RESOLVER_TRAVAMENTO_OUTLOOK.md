# 🔧 Resolver Travamento no Outlook - AutoDiscover

## ⚠️ Problema: Tela Travada "Waiting for your email provider..."

Se o Outlook está travado na tela de AutoDiscover, siga estes passos:

---

## ✅ Solução Rápida: Configuração Manual

### Passo 1: Cancelar o AutoDiscover

1. Clique no **X** (fechar) no canto superior direito da janela
2. Ou pressione **ESC**
3. Isso cancelará a tentativa de AutoDiscover

### Passo 2: Configurar Manualmente

1. Na tela de adicionar conta, clique em **"Configuração Manual"** ou **"Configurações Avançadas"**
2. Selecione **"IMAP"**

### Passo 3: Preencher Dados

**Informações do Servidor:**
- **Servidor de entrada (IMAP):** `mail.innexar.app`
- **Porta:** `993`
- **Criptografia:** `SSL/TLS`
- **Servidor de saída (SMTP):** `mail.innexar.app`
- **Porta:** `587`
- **Criptografia:** `STARTTLS`

**Informações de Logon:**
- **Nome de usuário:** `comercial@innexar.app` (email completo)
- **Senha:** `Dhv@787475`

### Passo 4: Mais Configurações

Clique em **"Mais Configurações"** ou **"Configurações Avançadas"**:

**Aba "Servidor de Saída":**
- ☑ Marque **"Meu servidor de saída (SMTP) requer autenticação"**
- Selecione **"Usar as mesmas configurações do meu servidor de correio de entrada"**

**Aba "Avançado":**
- **Servidor de entrada (IMAP):** `993`
- **Tipo de conexão criptografada:** `SSL/TLS`
- **Servidor de saída (SMTP):** `587`
- **Tipo de conexão criptografada:** `STARTTLS`

### Passo 5: Testar e Salvar

1. Clique em **"Testar Configurações da Conta"**
2. Aguarde os testes completarem
3. Se tudo estiver OK, clique em **"Fechar"**
4. Clique em **"Avançar"** → **"Concluir"**

---

## 🔍 Por que o AutoDiscover Travou?

Possíveis causas:
1. **Firewall bloqueando** a conexão
2. **Servidor demorando** para responder
3. **AutoDiscover não configurado** corretamente no Mailcow
4. **Timeout** na conexão

---

## ✅ Solução Permanente: Desabilitar AutoDiscover

Se o AutoDiscover continuar travando, você pode:

### Opção 1: Sempre Usar Configuração Manual

Ao adicionar contas, sempre clique em **"Configuração Manual"** em vez de deixar o AutoDiscover tentar.

### Opção 2: Configurar AutoDiscover no Mailcow

O AutoDiscover já deve estar configurado, mas você pode verificar:
- Acesse: https://mail.innexar.app/autodiscover/autodiscover.xml
- Deve retornar um XML com as configurações

---

## 📋 Configuração Rápida para Todas as Contas

Para evitar travamentos, use sempre **Configuração Manual**:

### Dados Padrão para TODAS as contas:

**Servidores:**
- IMAP: `mail.innexar.app:993` (SSL/TLS)
- SMTP: `mail.innexar.app:587` (STARTTLS)

**Credenciais:**
- Usuário: `email@dominio.com` (email completo)
- Senha: `Dhv@787475`

**Mais Configurações:**
- Servidor de saída requer autenticação: ✅ SIM
- Usar mesmas credenciais: ✅ SIM

---

## 🚀 Dica: Configurar Rápido

1. **Sempre clique em "Configuração Manual"** ao adicionar conta
2. **Copie e cole** as configurações acima
3. **Mude apenas o email** para cada conta
4. **Use a mesma senha** para todas: `Dhv@787475`

---

## ✅ Resumo

**Para a conta `comercial@innexar.app` que está travada:**

1. **Cancele** a tela atual (X ou ESC)
2. **Clique em "Configuração Manual"**
3. **Use estas configurações:**
   - IMAP: `mail.innexar.app:993` (SSL/TLS)
   - SMTP: `mail.innexar.app:587` (STARTTLS)
   - Usuário: `comercial@innexar.app`
   - Senha: `Dhv@787475`
4. **Teste e salve**

**Isso deve resolver o travamento!** ✅

