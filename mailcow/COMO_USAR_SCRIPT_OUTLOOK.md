# 🚀 Como Usar o Script PowerShell para Outlook

## 📋 Pré-requisitos

- **Windows** com PowerShell
- **Microsoft Outlook** instalado
- Script: `configurar_outlook_todas_contas.ps1`

---

## ⚡ Executar o Script

### Passo 1: Copiar o Script para o Windows

1. Copie o arquivo `configurar_outlook_todas_contas.ps1` para seu computador Windows
2. Salve em uma pasta (ex: `C:\Scripts\`)

### Passo 2: Abrir PowerShell como Administrador

1. Pressione `Win + X`
2. Selecione **"Windows PowerShell (Admin)"** ou **"Terminal (Admin)"**

### Passo 3: Executar o Script

```powershell
# Navegar até a pasta do script
cd C:\Scripts

# Permitir execução de scripts (se necessário)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Executar o script
.\configurar_outlook_todas_contas.ps1
```

---

## ✅ O que o Script Faz

1. ✅ Verifica se o Outlook está instalado
2. ✅ Cria arquivos de configuração para cada conta (18 arquivos)
3. ✅ Cria um arquivo resumo com todas as informações
4. ✅ Opcionalmente abre o Outlook para você

---

## 📄 Arquivos Criados pelo Script

Após executar, você terá:

### Arquivo Resumo:
- `RESUMO_CONFIGURACAO_OUTLOOK.txt` - Lista todas as contas e instruções

### Arquivos Individuais (18 arquivos):
- `outlook_config_info_innexar_app.txt`
- `outlook_config_contact_innexar_app.txt`
- `outlook_config_commercial_innexar_app.txt`
- ... (um para cada conta)

Cada arquivo contém:
- Email da conta
- Senha
- Configurações de servidor
- Instruções passo a passo

---

## 🎯 Depois de Executar o Script

### Opção 1: Usar AutoDiscover (Recomendado)

1. O script abrirá o Outlook (ou abra manualmente)
2. Para cada conta:
   - **Arquivo** → **Adicionar Conta**
   - Digite o email (use os arquivos criados como referência)
   - Digite a senha: `Dhv@787475`
   - Clique em **Conectar**
   - O AutoDiscover deve funcionar automaticamente!

### Opção 2: Configuração Manual

Se AutoDiscover não funcionar, use os arquivos de configuração criados:
- Abra o arquivo da conta (ex: `outlook_config_info_innexar_app.txt`)
- Siga as instruções passo a passo
- Configure manualmente no Outlook

---

## 📋 Lista de Contas que Serão Configuradas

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

## 🔧 Troubleshooting

### Erro: "execution of scripts is disabled"

**Solução:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Erro: "Outlook não encontrado"

**Solução:**
- Verifique se o Outlook está instalado
- Tente abrir o Outlook manualmente primeiro

### Script não cria arquivos

**Solução:**
- Verifique se você tem permissão de escrita na pasta
- Execute PowerShell como Administrador

---

## 💡 Dica

O script cria arquivos de referência para facilitar a configuração manual. Use-os como guia ao adicionar cada conta no Outlook!

---

## ✅ Resumo

1. Copie o script para Windows
2. Execute no PowerShell como Admin
3. Use os arquivos criados como referência
4. Configure cada conta no Outlook (AutoDiscover ou manual)
5. Organize por empresa usando Pastas de Pesquisa

**Tempo estimado:** ~30-40 minutos para todas as 18 contas

