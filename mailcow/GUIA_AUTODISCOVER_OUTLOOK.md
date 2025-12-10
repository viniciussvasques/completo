# 📧 Guia Completo: AutoDiscover + Organização Manual no Outlook

## ✅ Método AutoDiscover (Mais Rápido)

O Mailcow já tem AutoDiscover configurado! Isso significa que o Outlook pode detectar automaticamente as configurações do servidor.

---

## 🚀 Passo 1: Configurar Todas as Contas (AutoDiscover)

### Para cada conta de email:

#### 1.1. Abrir Assistente de Adicionar Conta

1. Abra o **Microsoft Outlook**
2. Vá em **Arquivo** (File) → **Adicionar Conta** (Add Account)
   - Ou: **Arquivo** → **Informações da Conta** → **Adicionar Conta**

#### 1.2. Inserir Email e Senha

1. Na tela que aparecer, digite:
   - **Endereço de email:** `info@innexar.app` (ou outro email)
   - **Senha:** `Dhv@787475`
2. Clique em **Conectar** (Connect) ou **Avançar** (Next)

#### 1.3. AutoDiscover Funciona!

O Outlook vai:
- ✅ Detectar automaticamente o servidor `mail.innexar.app`
- ✅ Configurar IMAP na porta 993 (SSL/TLS)
- ✅ Configurar SMTP na porta 587 (STARTTLS)
- ✅ Configurar autenticação automaticamente

**Se funcionar:** A conta será adicionada automaticamente! ✅

**Se não funcionar:** Veja "Configuração Manual" abaixo.

---

## 📋 Lista de Contas para Configurar

### Configure PRIMEIRO todas as contas de INNEXAR.APP:

1. ✅ `info@innexar.app`
2. ✅ `contact@innexar.app`
3. ✅ `commercial@innexar.app`
4. ✅ `sales@innexar.app`
5. ✅ `support@innexar.app`
6. ✅ `admin@innexar.app`
7. ✅ `noreply@innexar.app`
8. ✅ `marketing@innexar.app`
9. ✅ `finance@innexar.app`

### Depois configure todas as contas de MECANICA365.COM:

1. ✅ `info@mecanica365.com`
2. ✅ `contato@mecanica365.com`
3. ✅ `comercial@mecanica365.com`
4. ✅ `vendas@mecanica365.com`
5. ✅ `suporte@mecanica365.com`
6. ✅ `admin@mecanica365.com`
7. ✅ `noreply@mecanica365.com`
8. ✅ `marketing@mecanica365.com`
9. ✅ `financeiro@mecanica365.com`

**Senha para todas:** `Dhv@787475`

---

## 🔧 Se AutoDiscover Não Funcionar (Configuração Manual)

Se o Outlook não detectar automaticamente:

### 1. Clique em "Configuração Manual" ou "Configurações Avançadas"

### 2. Selecione "IMAP"

### 3. Preencha os Dados:

**Informações do Servidor:**
- **Servidor de entrada (IMAP):** `mail.innexar.app`
- **Porta:** `993`
- **Criptografia:** `SSL/TLS`
- **Servidor de saída (SMTP):** `mail.innexar.app`
- **Porta:** `587`
- **Criptografia:** `STARTTLS`

**Informações de Logon:**
- **Nome de usuário:** `email@dominio.com` (email completo)
- **Senha:** `Dhv@787475`

### 4. Mais Configurações:

Clique em **"Mais Configurações"** ou **"Configurações Avançadas"**:

**Aba "Servidor de Saída":**
- ☑ Marque **"Meu servidor de saída (SMTP) requer autenticação"**
- Selecione **"Usar as mesmas configurações do meu servidor de correio de entrada"**

**Aba "Avançado":**
- **Servidor de entrada (IMAP):** `993`
- **Tipo de conexão criptografada:** `SSL/TLS`
- **Servidor de saída (SMTP):** `587`
- **Tipo de conexão criptografada:** `STARTTLS`

### 5. Testar e Salvar:

1. Clique em **"Testar Configurações da Conta"**
2. Aguarde os testes
3. Se tudo estiver OK, clique em **"Fechar"**
4. Clique em **"Avançar"** → **"Concluir"**

---

## 📁 Passo 2: Organizar por Empresa (Manual)

Após adicionar todas as contas, organize-as por empresa:

### Método 1: Usar Pastas de Pesquisa (Recomendado)

#### 2.1. Criar Pasta de Pesquisa para INNEXAR.APP

1. No Outlook, no painel esquerdo, clique com botão direito em **"Pastas de Pesquisa"** ou **"Search Folders"**
2. Selecione **"Nova Pasta de Pesquisa"** ou **"New Search Folder"**
3. Escolha **"Criar uma pasta de pesquisa personalizada"** ou **"Create a custom Search Folder"**
4. Clique em **"Escolher"** ou **"Choose"**
5. Na janela que abrir:
   - **Nome:** `INNEXAR - Todas as Contas`
   - Clique em **"Critérios"** ou **"Criteria"**
   - Na aba **"Avançado"**:
     - **Campo:** `De` (From)
     - **Condição:** `contém` (contains)
     - **Valor:** `@innexar.app`
   - Clique em **"Adicionar à lista"** → **"OK"**
6. Clique em **"OK"** para criar a pasta

#### 2.2. Criar Pasta de Pesquisa para MECANICA365.COM

Repita o processo acima, mas use:
- **Nome:** `MECANICA 365 - Todas as Contas`
- **Valor:** `@mecanica365.com`

### Método 2: Usar Regras para Organizar

#### 2.3. Criar Regra para INNEXAR.APP

1. Vá em **Arquivo** → **Gerenciar Regras e Alertas** → **Regras de Email**
2. Clique em **"Nova Regra"**
3. Selecione **"Aplicar regra em mensagens recebidas"**
4. Clique em **"Avançar"**
5. Marque **"com palavras específicas no endereço do remetente"**
6. Clique em **"palavras específicas"** e digite: `@innexar.app`
7. Clique em **"Adicionar"** → **"OK"**
8. Clique em **"Avançar"**
9. Marque **"mover para a pasta especificada"**
10. Clique em **"pasta especificada"** e crie/selecione a pasta **"INNEXAR"**
11. Clique em **"OK"** → **"Avançar"** → **"Concluir"**
12. Dê um nome: `Organizar INNEXAR`
13. Marque **"Executar esta regra agora"**
14. Clique em **"Concluir"**

#### 2.4. Criar Regra para MECANICA365.COM

Repita o processo acima, mas:
- Use: `@mecanica365.com`
- Pasta: **"MECANICA 365"**

### Método 3: Organizar Visualmente (Mais Simples)

#### 2.5. Criar Pastas de Empresa

1. No painel esquerdo, clique com botão direito em sua conta principal
2. Selecione **"Nova Pasta"**
3. Nome: `INNEXAR`
4. Repita e crie: `MECANICA 365`

#### 2.6. Arrastar Contas para as Pastas

1. No painel esquerdo, você verá todas as contas listadas
2. Arraste cada conta de `@innexar.app` para a pasta **"INNEXAR"**
3. Arraste cada conta de `@mecanica365.com` para a pasta **"MECANICA 365"**

**Nota:** Isso não move os emails, apenas organiza visualmente as contas.

---

## 🎯 Passo 3: Verificar e Testar

### 3.1. Verificar Todas as Contas

1. Vá em **Arquivo** → **Configurações da Conta** → **Configurações da Conta**
2. Você deve ver todas as 18 contas listadas
3. Verifique se estão organizadas corretamente

### 3.2. Testar Envio e Recebimento

Para cada empresa, teste:
1. Envie um email de teste de uma conta
2. Receba o email em outra conta
3. Verifique se está funcionando

---

## 📊 Resumo Visual da Organização

```
Outlook
├── INNEXAR (Pasta de Pesquisa ou Grupo)
│   ├── info@innexar.app
│   ├── contact@innexar.app
│   ├── commercial@innexar.app
│   ├── sales@innexar.app
│   ├── support@innexar.app
│   ├── admin@innexar.app
│   ├── noreply@innexar.app
│   ├── marketing@innexar.app
│   └── finance@innexar.app
│
└── MECANICA 365 (Pasta de Pesquisa ou Grupo)
    ├── info@mecanica365.com
    ├── contato@mecanica365.com
    ├── comercial@mecanica365.com
    ├── vendas@mecanica365.com
    ├── suporte@mecanica365.com
    ├── admin@mecanica365.com
    ├── noreply@mecanica365.com
    ├── marketing@mecanica365.com
    └── financeiro@mecanica365.com
```

---

## ⏱️ Tempo Estimado

- **Configurar 18 contas via AutoDiscover:** ~20-30 minutos
  - ~1-2 minutos por conta
- **Organizar por empresa:** ~5-10 minutos
- **Total:** ~30-40 minutos

---

## 💡 Dicas para Acelerar

### 1. Use Atalhos de Teclado

- `Ctrl + Shift + A` - Adicionar nova conta (algumas versões)
- `Alt + F` → `A` - Arquivo → Adicionar Conta

### 2. Configure em Lotes

Configure todas as contas de uma empresa de uma vez, depois organize, depois configure a outra empresa.

### 3. Use Templates

Se precisar configurar manualmente, mantenha as configurações abertas em um arquivo de texto para copiar/colar rapidamente.

---

## 🆘 Troubleshooting

### AutoDiscover não funciona

**Solução:** Use configuração manual (veja seção acima)

### Não consigo criar Pasta de Pesquisa

**Solução:** Use o Método 3 (organização visual) ou Método 2 (regras)

### Emails não aparecem organizados

**Solução:** 
- Verifique se as regras estão ativas
- Execute as regras manualmente: **Gerenciar Regras** → **Executar Regras Agora**

### Contas não aparecem no painel

**Solução:**
- Vá em **Arquivo** → **Configurações da Conta**
- Verifique se todas as contas estão listadas
- Se não estiverem, adicione novamente

---

## ✅ Checklist Final

Após configurar tudo:

- [ ] Todas as 9 contas de INNEXAR.APP configuradas
- [ ] Todas as 9 contas de MECANICA365.COM configuradas
- [ ] Pastas de Pesquisa ou Regras criadas
- [ ] Teste de envio funcionando
- [ ] Teste de recebimento funcionando
- [ ] Organização visual verificada

---

## 🎉 Pronto!

Agora você tem todas as contas organizadas por empresa no Outlook!

**INNEXAR.APP** e **MECANICA365.COM** estão separadas e fáceis de gerenciar! 🚀

