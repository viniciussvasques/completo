# 🔐 Guia Visual: Como Obter API Key do Mailcow

## 📸 Baseado na Tela que Você Está Vendo

Você está na tela correta! Siga estes passos:

---

## ✅ Passo 1: Escolher a Seção Correta

**Use a seção da DIREITA: "Acesso de leitura e gravação"** (Read and write access)

⚠️ **NÃO use** a seção da esquerda (somente leitura), pois ela não permite criar contas!

---

## ✅ Passo 2: Adicionar Seu IP na Whitelist

1. Na seção **"Acesso de leitura e gravação"** (direita)
2. Encontre o campo: **"Permita o acesso à API a partir dessas notações de rede IPS/CIDR:"**
3. Clique na área de texto grande (vazia)
4. Digite seu IP. Exemplos:
   - Se estiver no servidor: `38.100.203.70`
   - Se estiver acessando de outro lugar: digite o IP do seu computador
   - Para permitir qualquer IP (menos seguro): `0.0.0.0/0`
   - Para permitir toda a rede do servidor: `38.100.203.0/24`

**Exemplo:**
```
38.100.203.70
```

---

## ✅ Passo 3: Gerar a API Key

1. Na mesma seção (direita), encontre o botão: **"Regenerar chave de API"** (Regenerate API key)
2. Clique no botão **"Regenerar chave de API"**
3. Uma nova chave será gerada
4. A chave aparecerá no campo **"Chave de API:"** (atualmente mostra "-")

⚠️ **IMPORTANTE:** A chave será mostrada apenas uma vez! Copie imediatamente!

---

## ✅ Passo 4: Copiar a API Key

1. A chave aparecerá no campo **"Chave de API:"**
2. **COPIE A CHAVE COMPLETA** (geralmente é uma string longa)
3. Cole em um local seguro (bloco de notas, gerenciador de senhas)

---

## ✅ Passo 5: Salvar as Alterações

1. Clique no botão verde **"Salvar alterações"** (Save changes)
2. Aguarde a confirmação de sucesso

---

## 🔍 Verificar se Está Funcionando

Após salvar, você pode testar se a API está funcionando:

```bash
curl -X GET "https://mail.innexar.app/api/v1/get/mailbox/all" \
  -H "X-API-Key: SUA_CHAVE_AQUI" | jq '.'
```

Se retornar uma lista (mesmo que vazia), está funcionando! ✅

---

## 📋 Resumo Visual da Tela

```
┌─────────────────────────────────────────────────────────┐
│  Acesso somente para leitura    │  Acesso de leitura e   │
│  (Read-only)                    │  gravação (Read-write) │
│                                 │  ⭐ USE ESTA!          │
├─────────────────────────────────┼───────────────────────┤
│  [Campo Whitelist IP]           │  [Campo Whitelist IP] │
│  ← Adicione seu IP aqui         │  ← Adicione seu IP    │
│                                 │                       │
│  ☐ Ignorar verificação de IP    │  ☐ Ignorar verificação│
│                                 │                       │
│  Chave de API: -                │  Chave de API: -      │
│                                 │  ← Aparecerá aqui     │
│                                 │                       │
│  ☑ Ativar API                   │  ☑ Ativar API        │
│                                 │                       │
│  [Salvar] [Regenerar chave]     │  [Salvar] [Regenerar]│
│                                 │  ← Clique aqui!       │
└─────────────────────────────────┴───────────────────────┘
```

---

## ⚠️ Dicas Importantes

1. **Use sempre a seção da DIREITA** (leitura e gravação)
2. **Adicione seu IP antes de gerar a chave** (mais seguro)
3. **Copie a chave imediatamente** após gerar
4. **Se perder a chave**, clique em "Regenerar chave de API" novamente
5. **A checkbox "Ignorar verificação de IP"** pode ser marcada se quiser permitir acesso de qualquer IP (menos seguro)

---

## 🚀 Depois de Obter a API Key

Execute o script para criar todas as contas:

```bash
cd /projetos/mailcow
./criar_emails_empresa.sh
```

Quando o script pedir a API Key, cole a chave que você copiou!

---

## 🆘 Problemas Comuns

### A chave não aparece
- Clique em "Regenerar chave de API"
- A chave aparecerá no campo "Chave de API:"

### Erro "IP not whitelisted"
- Verifique se adicionou o IP correto na whitelist
- Se estiver no servidor, use: `38.100.203.70`
- Ou marque a checkbox "Ignorar verificação de IP"

### Não consigo copiar a chave
- A chave pode estar mascarada (mostrando "-")
- Clique em "Regenerar chave de API" novamente
- A nova chave aparecerá e você poderá copiar

---

## ✅ Checklist

- [ ] Estou na seção "Acesso de leitura e gravação" (direita)
- [ ] Adicionei meu IP na whitelist
- [ ] Cliquei em "Regenerar chave de API"
- [ ] Copiei a chave completa
- [ ] Cliquei em "Salvar alterações"
- [ ] Testei a API (opcional)

**Pronto! Agora você pode usar a API Key nos scripts! 🎉**

