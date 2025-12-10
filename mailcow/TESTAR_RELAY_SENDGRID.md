# ✅ Testar Relay SendGrid

## 📋 Checklist de Configuração

Marque conforme verificar:

- [x] ✅ Registros DNS do SendGrid adicionados no Cloudflare
  - [x] CNAME: em9640.innexar.app
  - [x] CNAME: s1._domainkey.innexar.app
  - [x] CNAME: s2._domainkey.innexar.app
  - [x] TXT: _dmarc.innexar.app
  - [x] SPF atualizado com include:sendgrid.net

- [ ] ⚠️ **IMPORTANTE:** Verificar se o domínio está usando o relay
  1. Acesse: https://mail.innexar.app
  2. Vá em **Configuration** → **Mail Setup** → **Domains**
  3. Clique em **Edit** no domínio `innexar.app`
  4. Verifique se o campo **"Relay Transport"** está selecionado com o relay do SendGrid
  5. Se não estiver, selecione e salve

## 🧪 Testar Envio de Email

### 1. Teste via Formulário do Site

1. Acesse: https://innexar.app/pt/contact
2. Preencha o formulário com:
   - Seu nome
   - Um email externo (Gmail, Outlook, etc.) para receber a resposta automática
   - Mensagem de teste
3. Envie o formulário
4. Verifique:
   - ✅ Você recebe o email em `comercial@innexar.app`
   - ✅ O cliente recebe a resposta automática no email externo

### 2. Verificar Logs

Se o email não chegar, verifique os logs:

```bash
# Logs do Mailcow
cd /projetos/mailcow
docker compose logs postfix-mailcow --tail 100 | grep -i -E "sendgrid|relay|error"

# Logs do site
cd /projetos/site-innexar
docker logs innexar-website --tail 100 | grep -i -E "email|error"
```

### 3. Verificar no SendGrid

1. Acesse: https://app.sendgrid.com/
2. Vá em **Activity** → **Email Activity**
3. Você verá todos os emails enviados
4. Verifique se há erros ou se foram entregues

## 🔍 Verificar Configuração do Relay

### Via Interface Web

1. Acesse: https://mail.innexar.app
2. Vá em **Configuration** → **Routing**
3. Verifique se o relay `smtp.sendgrid.net:587` está:
   - ✅ Listado
   - ✅ Ativo (não desativado)
   - ✅ Com status verde

### Verificar se Domínio Está Usando Relay

1. No Mailcow, vá em **Configuration** → **Mail Setup** → **Domains**
2. Clique em **Edit** no domínio `innexar.app`
3. No campo **"Relay Transport"**, deve estar selecionado o relay do SendGrid
4. Se não estiver, selecione e salve

## 🆘 Problemas Comuns

### Email não chega no cliente externo

**Verificar:**
1. ✅ Relay está ativo no Mailcow?
2. ✅ Domínio está usando o relay?
3. ✅ API Key do SendGrid está correta?
4. ✅ Registros DNS do SendGrid estão propagados? (pode levar alguns minutos)

**Solução:**
- Verifique os logs do Mailcow para erros
- Verifique o painel do SendGrid para ver se o email foi aceito
- Aguarde alguns minutos para propagação DNS

### Erro: "Authentication failed"

**Causa:** API Key do SendGrid incorreta ou username errado

**Solução:**
1. Verifique se o username é `apikey` (não sua API key)
2. Verifique se a password é sua API Key do SendGrid
3. Teste a API Key no SendGrid

### Relay não aparece na lista de domínios

**Solução:**
1. Recarregue a página
2. Verifique se o relay está ativo em Configuration → Routing
3. Se necessário, desative e reative o relay

## ✅ Tudo Funcionando?

Se os emails estão chegando corretamente:

1. ✅ Email para `comercial@innexar.app` funciona
2. ✅ Resposta automática para clientes externos funciona
3. ✅ Emails não vão para spam
4. ✅ SendGrid mostra emails como entregues

**Parabéns! O relay está configurado e funcionando! 🎉**

