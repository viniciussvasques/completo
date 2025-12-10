# 🔄 Problema: Loop de Email Interno

## ❌ Problema Identificado

Quando o site envia email para `comercial@innexar.app` (email interno), o Postfix está tentando entregar via SMTP externo em vez de usar o transporte virtual (LMTP), causando o erro:

```
mail for innexar.app loops back to myself
```

## 🔍 Causa

O Postfix está resolvendo o MX de `innexar.app` e tentando enviar via SMTP para `mail.innexar.app:25`, mas como é o mesmo servidor, detecta um loop.

**Deveria:** Usar `lmtp:inet:dovecot:24` (transporte virtual)

**Está fazendo:** Tentar enviar via SMTP externo para `mail.innexar.app:25`

## ✅ Solução

O problema pode estar relacionado à ordem das verificações no Postfix ou à configuração do transporte virtual. 

### Verificações Necessárias:

1. **Verificar se o domínio está configurado como virtual:**
   ```bash
   docker compose exec postfix-mailcow postmap -q "innexar.app" proxy:mysql:/opt/postfix/conf/sql/mysql_virtual_domains_maps.cf
   ```
   ✅ Deve retornar: `innexar.app`

2. **Verificar se a mailbox está configurada:**
   ```bash
   docker compose exec postfix-mailcow postmap -q "comercial@innexar.app" proxy:mysql:/opt/postfix/conf/sql/mysql_virtual_mailbox_maps.cf
   ```
   ✅ Deve retornar: `maildir:/var/vmail/innexar.app/comercial/`

3. **Verificar transporte virtual:**
   ```bash
   docker compose exec postfix-mailcow postconf virtual_transport
   ```
   ✅ Deve retornar: `virtual_transport = lmtp:inet:dovecot:24`

## 🔧 Possíveis Correções

### Opção 1: Verificar configuração do domínio no Mailcow

1. Acesse: https://mail.innexar.app
2. Configuration → Mail Setup → Domains
3. Verifique se `innexar.app` está:
   - ✅ Ativo
   - ✅ Sem relay configurado
   - ✅ Sem backupmx

### Opção 2: Reiniciar Postfix

```bash
cd /projetos/mailcow
docker compose restart postfix-mailcow
```

### Opção 3: Verificar logs detalhados

```bash
cd /projetos/mailcow
docker compose logs postfix-mailcow --tail 100 | grep -E "comercial@innexar.app|virtual|lmtp|loop"
```

## 📋 Status Atual

- ✅ Domínio configurado como virtual
- ✅ Mailbox configurada
- ✅ Transporte virtual configurado
- ❌ Postfix tentando usar SMTP externo para emails internos

## 🆘 Próximos Passos

Se o problema persistir, pode ser necessário:
1. Verificar se há alguma configuração customizada forçando SMTP
2. Verificar se há problemas com a ordem das verificações no Postfix
3. Contatar suporte do Mailcow ou verificar documentação

