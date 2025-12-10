# 🔧 Configuração DNS - Passo a Passo Detalhado

## 📋 O que Preciso de Você

Para configurar, preciso que você me forneça:
1. **Acesso ao Cloudflare** (token de API ou você faz manualmente seguindo os passos)
2. **Acesso ao Dynadot** (ou você faz manualmente seguindo os passos)

## 🎯 Opção 1: Você Configura Manualmente (Mais Rápido)

Siga estes passos exatos:

### No Cloudflare (innexar.app):

1. Acesse: https://dash.cloudflare.com
2. Selecione o domínio `innexar.app`
3. Vá em **DNS** → **Records**
4. Encontre o registro `mail` (tipo A)
5. Clique no registro para editar
6. **Clique no ícone laranja (cloud)** para desativar o proxy
7. Deve ficar **cinza** (sem nuvem)
8. Clique em **Save**

**Repita para:**
- `autodiscover` (se existir)
- `autoconfig` (se existir)

### No Dynadot (mecanica365.com):

1. Acesse: https://www.dynadot.com
2. Faça login
3. Vá em **My Domains** → **mecanica365.com** → **DNS**
4. Edite os seguintes registros:

**MX Record:**
- **Type**: MX
- **Host**: `@` ou deixe em branco
- **Priority**: `10`
- **Value**: `mail.innexar.app`
- **Remova**: Qualquer registro que aponte para `webhost.dynadot.com`

**CNAME Records:**
- **Type**: CNAME
- **Host**: `autodiscover`
- **Value**: `mail.innexar.app`
- **Remova**: Qualquer registro que aponte para IPs ou outros domínios

- **Type**: CNAME
- **Host**: `autoconfig`
- **Value**: `mail.innexar.app`
- **Remova**: Qualquer registro que aponte para IPs ou outros domínios

**TXT Record - SPF:**
- **Type**: TXT
- **Host**: `@` ou deixe em branco
- **Value**: `v=spf1 mx a:mail.innexar.app ~all`
- **Remova**: O registro antigo que tem `include:webhost-mail-out.dynadot.com`

**SRV Record (Adicionar novo):**
- **Type**: SRV
- **Service**: `_autodiscover._tcp`
- **Priority**: `0`
- **Weight**: `0`
- **Port**: `443`
- **Target**: `mail.innexar.app`

## 🎯 Opção 2: Usar APIs (Se Você Tiver Tokens)

Se você tiver tokens de API, posso criar scripts para automatizar. Me forneça:

1. **Cloudflare API Token** (com permissões de DNS)
2. **Dynadot API Key** (se disponível)

## 🎯 Opção 3: Eu Crio Scripts que Você Executa

Posso criar scripts que você executa localmente se tiver:
- Cloudflare API Token
- Acesso via linha de comando

## 📝 O que Posso Fazer Agora

Posso criar:
1. ✅ Scripts de verificação (para você ver o que está errado)
2. ✅ Instruções muito detalhadas com screenshots
3. ✅ Scripts de configuração (se você tiver APIs)
4. ✅ Verificação automática após configurar

## 🚀 Vamos Começar?

Me diga qual opção você prefere:
- **A) Manual** - Eu te guio passo a passo
- **B) API** - Você me fornece tokens e eu automatizo
- **C) Scripts** - Eu crio scripts que você executa

Ou se preferir, posso criar um script de verificação primeiro para você ver exatamente o que precisa ser corrigido.

