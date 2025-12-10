# 🔍 Análise dos Logs - Problema AutoDiscover

## 📊 Problema Identificado nos Logs

### Erros Encontrados:

1. **401 Unauthorized** nas requisições POST:
```
POST /autodiscover/autodiscover.xml HTTP/1.1" 401
```

2. **InvalidProtocol** no JSON:
```
{"ErrorCode":"InvalidProtocol","ErrorMessage":"The given protocol value '' is invalid. Supported values are 'ActiveSync,AutodiscoverV1'"}
```

3. **Outlook tentando ActiveSync** mas Mailcow não suporta para IMAP:
```
GET /autodiscover/autodiscover.json/v1.0/comercial@innexar.app?Protocol=ActiveSync
```

---

## 🔧 Causa do Travamento

O Outlook está:
1. Tentando descobrir configurações via AutoDiscover
2. Recebendo 401 (não autorizado) porque precisa autenticar primeiro
3. Tentando usar ActiveSync (que não está configurado para IMAP)
4. Ficando travado esperando uma resposta que nunca vem

---

## ✅ Soluções

### Solução 1: Usar Configuração Manual (Recomendado)

**Sempre use "Configuração Manual" ao adicionar contas IMAP no Outlook.**

O AutoDiscover do Mailcow funciona melhor para:
- Exchange/ActiveSync
- Configurações já autenticadas

Para IMAP, é mais confiável configurar manualmente.

---

### Solução 2: Verificar Configuração AutoDiscover no Mailcow

O AutoDiscover está funcionando, mas requer autenticação. Você pode verificar:

```bash
# Testar AutoDiscover com autenticação
curl -u comercial@innexar.app:Dhv@787475 \
  https://mail.innexar.app/autodiscover/autodiscover.xml
```

---

### Solução 3: Configurar Outlook para Ignorar AutoDiscover

No Outlook, você pode:
1. **Sempre escolher "Configuração Manual"** ao adicionar contas
2. **Desabilitar AutoDiscover** nas configurações avançadas (se disponível)

---

## 📋 Configuração Manual (Sempre Funciona)

Para evitar travamentos, **sempre use configuração manual**:

### Dados para TODAS as contas:

**Servidores:**
- IMAP: `mail.innexar.app:993` (SSL/TLS)
- SMTP: `mail.innexar.app:587` (STARTTLS)

**Credenciais:**
- Usuário: `email@dominio.com` (completo)
- Senha: `Dhv@787475`

**Mais Configurações:**
- Servidor SMTP requer autenticação: ✅ SIM
- Usar mesmas credenciais: ✅ SIM

---

## 🔍 Logs Relevantes

### Requisições AutoDiscover:
```
POST /autodiscover/autodiscover.xml → 401 (não autorizado)
GET /autodiscover/autodiscover.json/v1.0/comercial@innexar.app?Protocol=ActiveSync → 200
```

### Erro no JSON:
```
{"ErrorCode":"InvalidProtocol","ErrorMessage":"The given protocol value '' is invalid. Supported values are 'ActiveSync,AutodiscoverV1'"}
```

---

## 💡 Recomendação

**Para evitar travamentos futuros:**

1. ✅ **Sempre use "Configuração Manual"** ao adicionar contas IMAP
2. ✅ **Não dependa do AutoDiscover** para contas IMAP no Mailcow
3. ✅ **Use os dados de configuração manual** que sempre funcionam

---

## ✅ Resumo

**Problema:** AutoDiscover retorna 401 e Outlook fica travado esperando resposta.

**Solução:** Use sempre configuração manual para contas IMAP.

**Dados:** IMAP `mail.innexar.app:993` (SSL/TLS), SMTP `mail.innexar.app:587` (STARTTLS)

**Pronto!** Isso resolve o travamento! 🎉

