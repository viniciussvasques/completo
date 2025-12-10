# 📧 Configuração DNS para mecanica365.com no Mailcow

## 🎯 Domínio Configurado no Mailcow

- **Domínio**: `mecanica365.com`
- **Hostname do Mailcow**: `mail.innexar.app`
- **Descrição**: mecanica365

## 📋 Registros DNS Necessários

Configure os seguintes registros DNS no seu provedor de domínio (onde você gerencia o DNS do `mecanica365.com`):

### 1. Registros A/AAAA (IPv4 e IPv6)

```
mail.mecanica365.com          A     → IP do servidor (mesmo IP de mail.innexar.app)
autodiscover.mecanica365.com  A     → IP do servidor
autoconfig.mecanica365.com    A     → IP do servidor
```

**Exemplo:**
```
mail.mecanica365.com          A     192.168.1.100
autodiscover.mecanica365.com  A     192.168.1.100
autoconfig.mecanica365.com    A     192.168.1.100
```

### 2. Registro MX (Mail Exchange)

```
mecanica365.com  MX  10  mail.innexar.app
```

**Prioridade**: 10 (quanto menor, maior a prioridade)

### 3. Registro TXT - SPF (Sender Policy Framework)

```
mecanica365.com  TXT  "v=spf1 mx a:mail.innexar.app ~all"
```

Este registro autoriza o servidor `mail.innexar.app` a enviar emails em nome de `mecanica365.com`.

### 4. Registro TXT - DKIM (DomainKeys Identified Mail)

Após adicionar o domínio no Mailcow, você precisará obter a chave DKIM:

1. Acesse o painel do Mailcow: `https://mail.innexar.app`
2. Vá em **Configuration** → **Mail Setup**
3. Clique no domínio `mecanica365.com`
4. Role até a seção **DKIM**
5. Copie a chave pública DKIM (aparecerá algo como):

```
v=DKIM1; k=rsa; p=MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQC...
```

6. Adicione o registro TXT:

```
dkim._domainkey.mecanica365.com  TXT  "v=DKIM1; k=rsa; p=SUA_CHAVE_DKIM_AQUI"
```

### 5. Registro TXT - DMARC (Domain-based Message Authentication)

```
_dmarc.mecanica365.com  TXT  "v=DMARC1; p=none; rua=mailto:postmaster@mecanica365.com"
```

**Explicação:**
- `v=DMARC1` - Versão do DMARC
- `p=none` - Política inicial (não rejeita emails, apenas monitora)
- `rua=mailto:postmaster@mecanica365.com` - Email para relatórios

**Após testar, você pode mudar para:**
- `p=quarantine` - Coloca emails suspeitos em quarentena
- `p=reject` - Rejeita emails que falham na autenticação

### 6. Registros CNAME (Opcional, mas recomendado)

```
smtp.mecanica365.com  CNAME  mail.innexar.app
imap.mecanica365.com  CNAME  mail.innexar.app
pop3.mecanica365.com  CNAME  mail.innexar.app
```

## 🔍 Verificação DNS

Após configurar os registros DNS, aguarde a propagação (pode levar de alguns minutos a 24 horas, geralmente é mais rápido).

### Verificar se os registros estão corretos:

```bash
# Verificar MX
dig MX mecanica365.com

# Verificar SPF
dig TXT mecanica365.com

# Verificar DKIM
dig TXT dkim._domainkey.mecanica365.com

# Verificar DMARC
dig TXT _dmarc.mecanica365.com

# Verificar A records
dig A mail.mecanica365.com
dig A autodiscover.mecanica365.com
```

### Ferramentas online para verificação:

- **MXToolbox**: https://mxtoolbox.com/
- **DKIM Validator**: https://www.dmarcanalyzer.com/dkim-check/
- **SPF Record Checker**: https://mxtoolbox.com/spf.aspx

## 🔐 Gerar Certificados SSL

Após configurar o DNS e aguardar a propagação:

1. Acesse o painel do Mailcow
2. Vá em **Configuration** → **Mail Setup**
3. Clique no domínio `mecanica365.com`
4. Verifique se os registros DNS estão corretos (o Mailcow mostra avisos se algo estiver errado)
5. Reinicie o container `acme-mailcow`:

```bash
cd /projetos/mailcow
docker compose restart acme-mailcow
```

O Mailcow irá gerar automaticamente certificados SSL via Let's Encrypt para:
- `mail.mecanica365.com`
- `autodiscover.mecanica365.com`
- `autoconfig.mecanica365.com`

## 📧 Criar Contas de Email

Após configurar o DNS:

1. No painel do Mailcow, vá em **Configuration** → **Mailboxes**
2. Clique em **Add mailbox**
3. Preencha:
   - **Local part**: (ex: `contato`, `vendas`, `suporte`)
   - **Domain**: `mecanica365.com`
   - **Full name**: (nome completo)
   - **Password**: (senha forte)
   - **Quota**: (deixe em branco para usar a cota do domínio)
4. Clique em **Add**

**Exemplos de contas:**
- `contato@mecanica365.com`
- `vendas@mecanica365.com`
- `suporte@mecanica365.com`

## 🔄 Reiniciar SoGo (Importante!)

Após adicionar o domínio, você precisa reiniciar o SoGo:

```bash
cd /projetos/mailcow
docker compose restart sogo-mailcow
```

Isso atualiza a lista de endereços global (GAL) com o novo domínio.

## ✅ Checklist de Configuração

- [ ] Registros A/AAAA configurados
- [ ] Registro MX configurado
- [ ] Registro SPF configurado
- [ ] Registro DKIM configurado (após obter a chave no Mailcow)
- [ ] Registro DMARC configurado
- [ ] Registros CNAME configurados (opcional)
- [ ] Aguardar propagação DNS (verificar com `dig`)
- [ ] Reiniciar `acme-mailcow` para gerar certificados
- [ ] Reiniciar `sogo-mailcow` para atualizar GAL
- [ ] Criar contas de email
- [ ] Testar envio/recebimento de emails

## 🆘 Troubleshooting

### Certificados não são gerados
- Verifique se os registros DNS estão corretos
- Aguarde a propagação DNS completa
- Verifique os logs: `docker compose logs acme-mailcow`

### Emails não chegam
- Verifique o registro MX
- Verifique os logs do postfix: `docker compose logs postfix-mailcow`
- Verifique se o domínio está ativo no Mailcow

### Emails vão para spam
- Verifique se SPF, DKIM e DMARC estão configurados corretamente
- Use ferramentas de verificação (MXToolbox)
- Aguarde alguns dias para os provedores atualizarem a reputação

