# ✅ Configuração Anti-Spam Completa

## 🎉 Status: Tudo Configurado!

Todos os registros SPF, DKIM e DMARC foram configurados corretamente para prevenir emails indo para spam.

## 📋 Configuração Atual:

### ✅ SPF (Sender Policy Framework)
**mecanica365.com:**
```
v=spf1 mx a:mail.innexar.app ip4:38.100.203.70 ip6:2607:a540:400:3053::1 ~all
```

**O que faz:**
- Define quais servidores podem enviar emails
- `mx` = permite servidor MX
- `a:mail.innexar.app` = permite IP do servidor
- `ip4:` e `ip6:` = permite IPs específicos
- `~all` = soft fail (emails suspeitos são marcados)

### ✅ DKIM (DomainKeys Identified Mail)
**mecanica365.com:**
```
dkim._domainkey.mecanica365.com TXT
v=DKIM1;k=rsa;t=s;s=email;p=MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAuegUuWpBVJG6WO6lUXqfwg8rzEO6KVa4uMg4q2UEvTEgEaoL5SM6DH6HAGuiFYQyLeoHZrEwjMsUyXzsLM8yTI7Eqi4EHHJRmLjmU7rZtil5UufFJZjs7RpNp3tADgMwQF1i+OQvwOCitX6pIF6wyW7msSo3bgjsHUrr8AYEXahMVL9ay9IU/3SOSTVhGYZEdYrOp1Yob6MXTxjbxYYaFwspOcPKl4KbPSbNEVQj8DZEhQmm3KJpvxCXN3ODbnol+Ikvx39ixGtdY4oUFusW/YIGt/7yVzxILI8w6T21Pn+NcTL1CL+KGFS2zeBXQEZlHvRLApE9luZ9TtAIIXnf8wIDAQAB
```

**O que faz:**
- Assina digitalmente cada email
- Prova autenticidade do remetente
- Chave pública no DNS, chave privada no Mailcow

### ✅ DMARC (Domain-based Message Authentication)
**mecanica365.com:**
```
_dmarc.mecanica365.com TXT
v=DMARC1;p=quarantine;rua=mailto:dmarc@mecanica365.com;ruf=mailto:dmarc@mecanica365.com;fo=1;adkim=r;aspf=r
```

**O que faz:**
- `p=quarantine` = emails que falham autenticação vão para spam (não são rejeitados)
- `rua` = relatórios agregados (diários) enviados para dmarc@mecanica365.com
- `ruf` = relatórios de falhas (em tempo real) enviados para dmarc@mecanica365.com
- `fo=1` = gera relatórios mesmo quando SPF ou DKIM falham individualmente
- `adkim=r` = alinhamento DKIM relaxado
- `aspf=r` = alinhamento SPF relaxado

## 🔍 Como Verificar se Está Funcionando

### 1. Verificar Registros DNS
```bash
cd /projetos/mailcow
./verificar_antispam.sh
```

### 2. Testar Envio de Email

1. **Envie um email de teste** para Gmail, Outlook, etc.
2. **Verifique se não vai para spam**
3. **Veja os headers do email:**
   - Gmail: Abra o email → Três pontos → "Mostrar original"
   - Procure por:
     - `SPF: PASS` ✅
     - `DKIM: 'pass'` ✅
     - `DMARC: 'pass'` ✅

### 3. Ferramentas Online

- **MXToolbox SPF Check**: https://mxtoolbox.com/spf.aspx
- **DKIM Validator**: https://www.dmarcanalyzer.com/dkim/
- **DMARC Analyzer**: https://www.dmarcanalyzer.com/
- **Mail-Tester**: https://www.mail-tester.com/ (envie um email e veja a pontuação)

## 📊 Monitorar Relatórios DMARC

Após alguns dias, você receberá relatórios DMARC no email `dmarc@mecanica365.com`.

**O que fazer:**
1. Crie a mailbox `dmarc@mecanica365.com` no Mailcow
2. Ou configure um forward para outro email
3. Analise os relatórios para ver se há problemas

## 🚀 Evolução da Política (Após 1-2 Semanas)

Quando estiver confiante que tudo funciona:

### 1. Mudar DMARC para `p=reject` (Mais Rigoroso)
```bash
cd /projetos/mailcow
# Edite atualizar_dmarc_quarantine.sh
# Mude p=quarantine para p=reject
# Execute novamente
```

**Antes:** `p=quarantine` (emails vão para spam)
**Depois:** `p=reject` (emails são rejeitados completamente)

### 2. Mudar SPF para `-all` (Mais Rigoroso)
```bash
cd /projetos/mailcow
# Edite configurar_antispam_completo.sh
# Mude ~all para -all
# Execute novamente
```

**Antes:** `~all` (soft fail - marca como suspeito)
**Depois:** `-all` (hard fail - rejeita completamente)

## ⚠️ Problemas Comuns

### Email ainda vai para spam?

1. **Aguarde 24-48 horas** - Reputação do servidor leva tempo para melhorar
2. **Verifique se os registros propagaram:**
   ```bash
   dig TXT mecanica365.com +short
   dig TXT dkim._domainkey.mecanica365.com +short
   dig TXT _dmarc.mecanica365.com +short
   ```
3. **Verifique blacklists:**
   - https://mxtoolbox.com/blacklists.aspx
   - Se seu IP estiver em blacklist, solicite remoção
4. **Verifique logs do Mailcow:**
   ```bash
   cd /projetos/mailcow
   docker compose logs rspamd-mailcow | grep dkim
   ```

### DKIM não está funcionando?

1. Verifique se a chave DKIM no DNS está correta
2. Verifique se o selector está correto (deve ser `dkim`)
3. Verifique logs: `docker compose logs rspamd-mailcow`

## 📝 Scripts Disponíveis

- `configurar_antispam_completo.sh` - Configura SPF, DKIM e DMARC
- `verificar_antispam.sh` - Verifica se os registros estão corretos
- `atualizar_dmarc_quarantine.sh` - Atualiza DMARC para quarantine

## ✨ Resultado Esperado

Após configurar tudo corretamente:
- ✅ Emails autenticados com SPF, DKIM e DMARC
- ✅ Menor chance de ir para spam
- ✅ Melhor reputação do domínio
- ✅ Relatórios DMARC para monitoramento

**Aguarde 5-15 minutos para propagação DNS e depois teste enviando um email!**

