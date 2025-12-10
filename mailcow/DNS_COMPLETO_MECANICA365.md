# 📧 Configuração DNS Completa para mecanica365.com no Mailcow

## ⚠️ Problema Identificado

O Mailcow está mostrando que `mail.innexar.app` está apontando para IPs do Cloudflare (172.67.187.231, 104.21.48.196) em vez do IP real do servidor (38.100.203.70).

**Isso precisa ser corrigido primeiro!**

## 🔧 Correção Urgente: mail.innexar.app

### Registros A/AAAA para mail.innexar.app

O Mailcow precisa que `mail.innexar.app` aponte para o IP real do servidor:

```
mail.innexar.app  A     38.100.203.70
mail.innexar.app  AAAA  2607:a540:0400:3053:0000:0000:0000:0001
```

**Status atual**: Apontando para Cloudflare (errado)  
**Status correto**: Deve apontar para 38.100.203.70

### Registro PTR (Reverse DNS)

O registro PTR também precisa estar correto:

```
70.203.100.38.in-addr.arpa  PTR  mail.innexar.app
```

Isso é configurado no provedor do IP (99.network no seu caso).

## 📋 Registros DNS para mecanica365.com

### 1. Registro MX (Obrigatório)

```
mecanica365.com  MX  10  mail.innexar.app
```

**Status atual**: ✅ Configurado (webhost.dynadot.com - precisa mudar para mail.innexar.app)

### 2. Registros CNAME (Obrigatórios)

```
autodiscover.mecanica365.com  CNAME  mail.innexar.app
autoconfig.mecanica365.com    CNAME  mail.innexar.app
```

**Status atual**: ⚠️ Apontando para 104.21.26.123 (Cloudflare) - precisa mudar para mail.innexar.app

### 3. Registro SRV (Opcional, mas recomendado)

```
_autodiscover._tcp.mecanica365.com  SRV  0 0 443 mail.innexar.app
```

**Status atual**: ⚠️ Não configurado ou incorreto

### 4. Registro TXT - SPF (Obrigatório)

**Remova os includes do Dynadot e use apenas:**

```
mecanica365.com  TXT  "v=spf1 mx a:mail.innexar.app ~all"
```

**Status atual**: ⚠️ Tem includes do Dynadot que não são necessários

**Explicação:**
- `v=spf1` - Versão do SPF
- `mx` - Permite o servidor MX (mail.innexar.app)
- `a:mail.innexar.app` - Permite o IP do servidor mail.innexar.app
- `~all` - Soft fail (emails de outros servidores vão para spam, mas não são rejeitados)

### 5. Registro TXT - DKIM (Obrigatório)

Você já tem o registro DKIM configurado! ✅

```
dkim._domainkey.mecanica365.com  TXT  "v=DKIM1;k=rsa;t=s;s=email;p=MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAuegUuWpBVJG6WO6lUXqfwg8rzEO6KVa4uMg4q2UEvTEgEaoL5SM6DH6HAGuiFYQyLeoHZrEwjMsUyXzsLM8yTI7Eqi4EHHJRmLjmU7rZtil5UufFJZjs7RpNp3tADgMwQF1i+OQvwOCitX6pIF6wyW7msSo3bgjsHUrr8AYEXahMVL9ay9IU/3SOSTVhGYZEdYrOp1Yob6MXTxjbxYYaFwspOcPKl4KbPSbNEVQj8DZEhQmm3KJpvxCXN3ODbnol+Ikvx39ixGtdY4oUFusW/YIGt/7yVzxILI8w6T21Pn+NcTL1CL+KGFS2zeBXQEZlHvRLApE9luZ9TtAIIXnf8wIDAQAB"
```

**Status atual**: ✅ Configurado corretamente

### 6. Registro TXT - DMARC (Opcional, mas recomendado)

Você já tem configurado, mas pode personalizar:

```
_dmarc.mecanica365.com  TXT  "v=DMARC1;p=none;rua=mailto:postmaster@mecanica365.com"
```

**Status atual**: ✅ Configurado (usando email do Dynadot - pode mudar para seu email)

**Opções de política:**
- `p=none` - Apenas monitora (recomendado para começar)
- `p=quarantine` - Coloca emails suspeitos em quarentena
- `p=reject` - Rejeita emails que falham na autenticação

### 7. Registro TLSA (Opcional, para DANE)

```
_25._tcp.mail.innexar.app  TLSA  (gerado automaticamente pelo Mailcow)
```

**Status atual**: ⚠️ Timeout - não é crítico, mas pode ser configurado depois

## ✅ Checklist de Correções Necessárias

### Urgente (para o Mailcow funcionar):

- [ ] **Corrigir mail.innexar.app A record**: Deve apontar para 38.100.203.70 (não Cloudflare)
- [ ] **Corrigir mail.innexar.app AAAA record**: Deve apontar para 2607:a540:0400:3053:0000:0000:0000:0001
- [ ] **Corrigir MX de mecanica365.com**: Deve apontar para mail.innexar.app (não webhost.dynadot.com)
- [ ] **Corrigir CNAMEs**: autodiscover e autoconfig devem apontar para mail.innexar.app (não Cloudflare)
- [ ] **Corrigir SPF**: Remover includes do Dynadot, usar apenas mail.innexar.app

### Importante (para melhor funcionamento):

- [ ] **Adicionar SRV record**: _autodiscover._tcp.mecanica365.com
- [ ] **Personalizar DMARC**: Mudar email de relatórios para seu email

### Opcional (pode fazer depois):

- [ ] **Configurar TLSA**: Para DANE (não é crítico)
- [ ] **Verificar PTR record**: Já está correto (70.203.100.38.in-addr.arpa)

## 🔧 Como Corrigir no Dynadot

1. Acesse o painel do Dynadot
2. Vá em **DNS Management** para `mecanica365.com`
3. Edite os registros:

### Registros a Corrigir:

**MX Record:**
- **Host**: `@` ou `mecanica365.com`
- **Priority**: `10`
- **Value**: `mail.innexar.app`
- **Remova**: `webhost.dynadot.com`

**CNAME Records:**
- **Host**: `autodiscover`
- **Value**: `mail.innexar.app`
- **Remova**: Qualquer IP ou outro CNAME

- **Host**: `autoconfig`
- **Value**: `mail.innexar.app`
- **Remova**: Qualquer IP ou outro CNAME

**TXT Record - SPF:**
- **Host**: `@` ou `mecanica365.com`
- **Value**: `v=spf1 mx a:mail.innexar.app ~all`
- **Remova**: Os includes do Dynadot

**SRV Record (Adicionar):**
- **Service**: `_autodiscover._tcp`
- **Priority**: `0`
- **Weight**: `0`
- **Port**: `443`
- **Target**: `mail.innexar.app`

## 🔍 Verificação Após Configurar

Aguarde alguns minutos e verifique:

```bash
# Verificar MX
dig MX mecanica365.com

# Verificar CNAMEs
dig CNAME autodiscover.mecanica365.com
dig CNAME autoconfig.mecanica365.com

# Verificar SPF
dig TXT mecanica365.com

# Verificar SRV
dig SRV _autodiscover._tcp.mecanica365.com
```

## 📧 Após Corrigir

1. **Aguarde propagação DNS** (alguns minutos a algumas horas)
2. **Verifique no Mailcow**: A página de DNS deve mostrar todos os registros como corretos
3. **Reinicie acme-mailcow** para gerar certificados:
   ```bash
   cd /projetos/mailcow
   docker compose restart acme-mailcow
   ```

## 🆘 Problema Principal

O maior problema é que `mail.innexar.app` está passando pelo Cloudflare (proxy), mas o Mailcow precisa do IP real do servidor. 

**Solução:**
- No Cloudflare, desative o proxy (modo DNS apenas) para `mail.innexar.app`
- Ou configure o Cloudflare para não fazer proxy do subdomínio `mail.innexar.app`

Isso permitirá que o Mailcow funcione corretamente e que os certificados sejam gerados.

