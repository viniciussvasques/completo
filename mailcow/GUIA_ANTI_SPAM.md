# 🛡️ Guia Completo: Prevenir Emails Indo para Spam

## ✅ Configuração Aplicada

Todos os registros SPF, DKIM e DMARC foram configurados automaticamente via API do Cloudflare.

## 📋 O que foi configurado:

### 1. **SPF (Sender Policy Framework)** ✅

**mecanica365.com:**
```
v=spf1 mx a:mail.innexar.app ip4:38.100.203.70 ip6:2607:a540:400:3053::1 ~all
```

**innexar.app:**
```
v=spf1 mx a:mail.innexar.app ip4:38.100.203.70 ip6:2607:a540:400:3053::1 ~all
```

**O que faz:**
- Define quais servidores podem enviar emails em nome do domínio
- `mx` = permite o servidor MX (mail.innexar.app)
- `a:mail.innexar.app` = permite o IP do servidor mail.innexar.app
- `ip4:` e `ip6:` = permite IPs específicos
- `~all` = soft fail (emails de outros servidores são marcados, mas não rejeitados)

**Para ser mais rigoroso:**
- Mude `~all` para `-all` (rejeita completamente emails de servidores não autorizados)

### 2. **DKIM (DomainKeys Identified Mail)** ✅

**mecanica365.com:**
```
dkim._domainkey.mecanica365.com TXT
v=DKIM1;k=rsa;t=s;s=email;p=MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAuegUuWpBVJG6WO6lUXqfwg8rzEO6KVa4uMg4q2UEvTEgEaoL5SM6DH6HAGuiFYQyLeoHZrEwjMsUyXzsLM8yTI7Eqi4EHHJRmLjmU7rZtil5UufFJZjs7RpNp3tADgMwQF1i+OQvwOCitX6pIF6wyW7msSo3bgjsHUrr8AYEXahMVL9ay9IU/3SOSTVhGYZEdYrOp1Yob6MXTxjbxYYaFwspOcPKl4KbPSbNEVQj8DZEhQmm3KJpvxCXN3ODbnol+Ikvx39ixGtdY4oUFusW/YIGt/7yVzxILI8w6T21Pn+NcTL1CL+KGFS2zeBXQEZlHvRLApE9luZ9TtAIIXnf8wIDAQAB
```

**O que faz:**
- Assina digitalmente cada email enviado
- Prova que o email realmente veio do seu domínio
- Chave pública está no DNS, chave privada está no Mailcow

### 3. **DMARC (Domain-based Message Authentication)** ✅

**mecanica365.com:**
```
_dmarc.mecanica365.com TXT
v=DMARC1;p=quarantine;rua=mailto:dmarc@mecanica365.com;ruf=mailto:dmarc@mecanica365.com;fo=1;adkim=r;aspf=r
```

**innexar.app:**
```
_dmarc.innexar.app TXT
v=DMARC1;p=quarantine;rua=mailto:dmarc@innexar.app;ruf=mailto:dmarc@innexar.app;fo=1;adkim=r;aspf=r
```

**O que faz:**
- Define política para emails que falham autenticação SPF/DKIM
- `p=quarantine` = emails que falham vão para spam (não são rejeitados)
- `rua` = email para receber relatórios agregados (diários)
- `ruf` = email para receber relatórios de falhas (em tempo real)
- `fo=1` = gera relatórios mesmo quando SPF ou DKIM falham individualmente
- `adkim=r` = alinhamento DKIM relaxado
- `aspf=r` = alinhamento SPF relaxado

**Evolução da política DMARC:**
1. **p=none** → Apenas monitora (não faz nada)
2. **p=quarantine** → Marca como spam (configurado agora) ✅
3. **p=reject** → Rejeita completamente (use após alguns dias verificando que tudo funciona)

## 🔍 Como Verificar se Está Funcionando

### 1. Verificar Registros DNS

```bash
# SPF
dig TXT mecanica365.com +short | grep spf

# DKIM
dig TXT dkim._domainkey.mecanica365.com +short

# DMARC
dig TXT _dmarc.mecanica365.com +short
```

### 2. Testar Envio de Email

1. **Envie um email de teste** para Gmail, Outlook, etc.
2. **Verifique se não vai para spam**
3. **Veja os headers do email:**
   - Gmail: Abra o email → Três pontos → "Mostrar original"
   - Procure por:
     - `SPF: PASS`
     - `DKIM: 'pass'`
     - `DMARC: 'pass'`

### 3. Ferramentas Online de Verificação

- **MXToolbox**: https://mxtoolbox.com/spf.aspx
- **DMARC Analyzer**: https://www.dmarcanalyzer.com/
- **Mail-Tester**: https://www.mail-tester.com/

## 📊 Monitorar Relatórios DMARC

Após alguns dias, você receberá relatórios DMARC no email `dmarc@mecanica365.com`.

**O que fazer:**
1. Crie a mailbox `dmarc@mecanica365.com` no Mailcow
2. Ou configure um forward para outro email
3. Analise os relatórios para ver se há problemas

## 🚀 Próximos Passos (Após 1-2 Semanas)

Quando estiver confiante que tudo funciona:

1. **Mudar DMARC para `p=reject`:**
   ```bash
   cd /projetos/mailcow
   # Edite configurar_antispam_completo.sh
   # Mude p=quarantine para p=reject
   ./configurar_antispam_completo.sh
   ```

2. **Mudar SPF para `-all` (mais rigoroso):**
   ```bash
   # Mude ~all para -all no script
   ./configurar_antispam_completo.sh
   ```

## ⚠️ Problemas Comuns

### Email ainda vai para spam?

1. **Verifique se os registros DNS propagaram:**
   ```bash
   dig TXT mecanica365.com +short
   ```

2. **Verifique se o Mailcow está assinando emails com DKIM:**
   - Acesse o painel do Mailcow
   - Vá em Configuration → Mail Setup
   - Verifique se o domínio tem chave DKIM

3. **Aguarde 24-48 horas** para reputação do servidor melhorar

4. **Verifique blacklists:**
   - https://mxtoolbox.com/blacklists.aspx
   - Se seu IP estiver em blacklist, solicite remoção

### DKIM não está funcionando?

1. Verifique se a chave DKIM no DNS está correta
2. Verifique se o selector está correto (deve ser `dkim`)
3. Verifique logs do Mailcow: `docker compose logs rspamd-mailcow`

## 📝 Scripts Disponíveis

- `configurar_antispam_completo.sh` - Configura SPF, DKIM e DMARC
- `verificar_configuracao.sh` - Verifica se os registros estão corretos

## ✨ Resultado Esperado

Após configurar tudo corretamente:
- ✅ Emails autenticados com SPF, DKIM e DMARC
- ✅ Menor chance de ir para spam
- ✅ Melhor reputação do domínio
- ✅ Relatórios DMARC para monitoramento

**Aguarde 5-15 minutos para propagação DNS e depois teste enviando um email!**

