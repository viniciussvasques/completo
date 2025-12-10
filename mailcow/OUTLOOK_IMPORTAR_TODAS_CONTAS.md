# 📧 Importar Todas as Contas no Outlook de Uma Vez

## ✅ Método 1: Usar Arquivo de Perfil do Outlook (.prf)

### Criar Arquivo de Configuração

Crie um arquivo chamado `outlook_config.prf` com o seguinte conteúdo:

```prf
[General]
Custom=1
ProfileName=Mailcow - Todas as Contas
DefaultProfile=Yes
OverwriteProfile=Yes
ModifyDefaultProfileIfPresent=Yes

[Account1]
AccountName=Info Innexar
EmailAddress=info@innexar.app
POP3Server=mail.innexar.app
POP3UserName=info@innexar.app
POP3Password=Dhv@787475
POP3UseSPA=0
SMTPUseAuth=1
SMTPAuthUserName=info@innexar.app
SMTPAuthPassword=Dhv@787475
SMTPUseSPA=0
ConnectionType=IMAP
IMAPServer=mail.innexar.app
IMAPUserName=info@innexar.app
IMAPPassword=Dhv@787475
IMAPUseSPA=0
IMAPPort=993
IMAPSecurityType=SSL
SMTPPort=587
SMTPSecurityType=STARTTLS
SMTPServer=mail.innexar.app
```

**Nota:** O Outlook tem limitação de usar apenas um arquivo .prf por vez. Para múltiplas contas, use o Método 2.

---

## ✅ Método 2: Script PowerShell (Recomendado)

### Passo 1: Abrir PowerShell como Administrador

1. Pressione `Win + X`
2. Selecione **"Windows PowerShell (Admin)"** ou **"Terminal (Admin)"**

### Passo 2: Executar o Script

```powershell
cd C:\caminho\para\projetos\mailcow
.\configurar_outlook_automatico.ps1
```

**Nota:** O script prepara as configurações, mas o Outlook não permite adicionar contas IMAP via COM diretamente.

---

## ✅ Método 3: Usar AutoDiscover (Mais Fácil)

### Configurar AutoDiscover no Mailcow

O Mailcow já tem AutoDiscover configurado! Você pode usar isso:

1. No Outlook, vá em **Arquivo** → **Adicionar Conta**
2. Digite o email: `info@innexar.app`
3. Digite a senha: `Dhv@787475`
4. Clique em **Conectar**
5. O Outlook detectará automaticamente as configurações!

**Repita para cada conta.**

---

## ✅ Método 4: Criar Perfil do Outlook com Múltiplas Contas

### Passo 1: Criar Novo Perfil

1. Pressione `Win + R`
2. Digite: `outlook.exe /profiles`
3. Clique em **Adicionar**
4. Nome do perfil: `Mailcow - Todas as Contas`
5. Clique em **OK**

### Passo 2: Adicionar Todas as Contas

1. O Outlook abrirá com o novo perfil
2. Para cada conta:
   - **Arquivo** → **Adicionar Conta**
   - Digite email e senha
   - Configure manualmente se necessário

### Passo 3: Organizar por Empresa

No Outlook, você pode criar **Pastas de Pesquisa** ou **Grupos** para organizar:

1. Clique com botão direito em **Pastas**
2. **Nova Pasta** → Nome: `Innexar`
3. **Nova Pasta** → Nome: `Mecânica 365`
4. Arraste as contas para as pastas correspondentes

---

## ✅ Método 5: Usar Arquivo de Configuração em Lote

### Criar Script Batch

Crie um arquivo `configurar_outlook.bat`:

```batch
@echo off
echo Configurando contas do Outlook...

REM Abrir Outlook
start outlook.exe

REM Aguardar Outlook abrir
timeout /t 5

echo.
echo Agora configure as contas manualmente usando as informações:
echo.
echo INNEXAR.APP:
echo - info@innexar.app
echo - contact@innexar.app
echo - commercial@innexar.app
echo - sales@innexar.app
echo - support@innexar.app
echo - admin@innexar.app
echo - noreply@innexar.app
echo - marketing@innexar.app
echo - finance@innexar.app
echo.
echo MECANICA365.COM:
echo - info@mecanica365.com
echo - contato@mecanica365.com
echo - comercial@mecanica365.com
echo - vendas@mecanica365.com
echo - suporte@mecanica365.com
echo - admin@mecanica365.com
echo - noreply@mecanica365.com
echo - marketing@mecanica365.com
echo - financeiro@mecanica365.com
echo.
echo Senha para todas: Dhv@787475
echo.
pause
```

---

## 🎯 Método Recomendado: Configuração Manual Rápida

Como o Outlook não permite adicionar múltiplas contas IMAP automaticamente, o método mais eficiente é:

### 1. Preparar Lista de Contas

Tenha a lista de contas pronta (veja abaixo).

### 2. Configurar Rápido no Outlook

Para cada conta:
1. **Arquivo** → **Adicionar Conta**
2. Digite email e senha
3. Se não detectar automaticamente, clique em **Configuração manual**
4. Use as configurações padrão:
   - IMAP: `mail.innexar.app:993` (SSL/TLS)
   - SMTP: `mail.innexar.app:587` (STARTTLS)
   - Senha: `Dhv@787475`

### 3. Organizar por Empresa

Depois de adicionar todas:
1. Crie uma **Pasta de Pesquisa** chamada "Innexar"
2. Crie uma **Pasta de Pesquisa** chamada "Mecânica 365"
3. Configure as pastas para mostrar emails de cada domínio

---

## 📋 Lista Completa de Contas

### INNEXAR.APP (9 contas):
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

### MECANICA365.COM (9 contas):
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

## 💡 Dica: Usar Regras para Organizar

Após adicionar todas as contas, crie **Regras** no Outlook:

1. **Arquivo** → **Gerenciar Regras e Alertas**
2. **Nova Regra**
3. Configure:
   - **Quando chegar um email** → **de contas específicas**
   - **Mover para pasta** → **Innexar** ou **Mecânica 365**

Isso organizará automaticamente os emails por empresa!

---

## ✅ Resumo

**Infelizmente, o Outlook não permite adicionar múltiplas contas IMAP automaticamente via script.**

**Melhor método:**
1. Use **AutoDiscover** (método mais rápido)
2. Configure manualmente cada conta (leva ~2 minutos por conta)
3. Organize usando **Pastas de Pesquisa** ou **Regras**

**Tempo estimado:** ~30-40 minutos para configurar todas as 18 contas.

---

## 🚀 Alternativa: Usar Cliente de Email que Suporta Importação

Se você quiser uma solução mais automatizada, considere:
- **Thunderbird** (permite importar múltiplas contas via arquivo)
- **Mailbird** (interface mais simples)
- **eM Client** (suporta perfis múltiplos)

Todos esses clientes podem ser configurados mais rapidamente para múltiplas contas.

