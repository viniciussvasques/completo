# 🔐 Guia: Como Obter Token do Cloudflare para SSL Wildcard

## Método 1: Token DNS (Recomendado - Mais Seguro) ⭐

Este método cria um token específico apenas para editar DNS, com permissões limitadas.

### Passo 1: Acessar o Painel do Cloudflare

1. Acesse: **https://dash.cloudflare.com/login**
2. Faça login com sua conta do Cloudflare

### Passo 2: Criar o Token

1. No canto superior direito, clique no **ícone do seu perfil**
2. Selecione **"My Profile"** (Meu Perfil)
3. No menu lateral esquerdo, clique em **"API Tokens"**
4. Clique no botão **"Create Token"** (Criar Token)

### Passo 3: Configurar o Token

**Opção A: Usar Template (Mais Fácil)**

1. Role a página até encontrar **"Edit zone DNS"**
2. Clique em **"Use template"** (Usar template)
3. Na seção **"Zone Resources"**:
   - Selecione **"Include"**
   - Escolha **"Specific zone"**
   - Selecione **"innexar.app"**
4. Clique em **"Continue to summary"**
5. Revise as permissões e clique em **"Create Token"**

**Opção B: Criar Token Personalizado**

1. Clique em **"Create Custom Token"**
2. Dê um nome: `Traefik DNS Challenge`
3. Em **"Permissions"**:
   - **Zone** → **DNS** → **Edit**
4. Em **"Zone Resources"**:
   - **Include** → **Specific zone** → **innexar.app**
5. Clique em **"Continue to summary"**
6. Revise e clique em **"Create Token"**

### Passo 4: Copiar o Token

⚠️ **IMPORTANTE**: O token será mostrado apenas UMA VEZ! Copie e guarde em local seguro.

1. Copie o token completo (começa com algo como `abc123...`)
2. Cole no arquivo `.env` como `CF_DNS_API_TOKEN`

---

## Método 2: Global API Key (Alternativa)

Este método usa a chave global da sua conta (menos seguro, mas mais simples).

### Passo 1: Acessar API Keys

1. Acesse: **https://dash.cloudflare.com/profile/api-tokens**
2. Role até a seção **"API Keys"**
3. Encontre **"Global API Key"**

### Passo 2: Obter a Chave

1. Clique em **"View"** ao lado de "Global API Key"
2. Digite sua senha do Cloudflare para confirmar
3. Copie a **Global API Key**
4. Anote também o **email da sua conta Cloudflare**

### Passo 3: Configurar no .env

Use no arquivo `.env`:
- `CF_API_EMAIL`: Seu email do Cloudflare
- `CF_API_KEY`: A Global API Key copiada

---

## 📝 Configuração no Servidor

### 1. Criar arquivo .env

```bash
cd /projetos/traefik
cp .env.example .env
nano .env
```

### 2. Editar o arquivo .env

**Se usar Token DNS (Recomendado):**
```bash
CF_DNS_API_TOKEN=seu-token-copiado-aqui
```

**Se usar Global API Key:**
```bash
CF_API_EMAIL=seu-email@exemplo.com
CF_API_KEY=sua-global-api-key-aqui
```

### 3. Salvar e sair

- Pressione `Ctrl + X`
- Digite `Y` para confirmar
- Pressione `Enter`

### 4. Verificar permissões

```bash
chmod 600 .env
```

### 5. Iniciar o Traefik

```bash
docker compose up -d
```

### 6. Verificar logs

```bash
docker logs traefik -f
```

Você deve ver mensagens sobre a geração do certificado. Pode levar alguns minutos.

---

## ✅ Verificar se Funcionou

### 1. Verificar certificado gerado

```bash
ls -la /projetos/traefik/acme/
```

Deve aparecer o arquivo `acme.json`

### 2. Verificar logs

```bash
docker logs traefik | grep -i certificate
```

Procure por mensagens como:
- "Certificate obtained"
- "Certificate renewed"

### 3. Testar acesso HTTPS

```bash
curl -I https://innexar.app
```

Deve retornar status 200 ou 307 (redirecionamento)

### 4. Verificar certificado no navegador

1. Acesse: **https://innexar.app**
2. Clique no **cadeado** na barra de endereço
3. Verifique se o certificado é válido e emitido por "Let's Encrypt"

---

## 🔧 Troubleshooting

### Erro: "Could not obtain certificates"

**Causa**: Token/API Key inválida ou permissões insuficientes

**Solução**:
1. Verifique se o token tem permissão "DNS - Edit"
2. Verifique se o token está para a zona correta (innexar.app)
3. Tente criar um novo token

### Erro: "DNS challenge failed"

**Causa**: DNS não está apontando para o servidor

**Solução**:
1. Verifique se os registros DNS estão corretos:
   ```bash
   dig innexar.app
   dig www.innexar.app
   ```
2. Deve apontar para: `38.100.203.70`

### Erro: "Rate limit exceeded"

**Causa**: Muitas tentativas de gerar certificado

**Solução**:
1. Aguarde 1 hora
2. Ou use staging do Let's Encrypt (não recomendado para produção)

---

## 📚 Recursos Úteis

- **Documentação Cloudflare API**: https://developers.cloudflare.com/api/
- **Documentação Traefik**: https://doc.traefik.io/traefik/
- **Let's Encrypt Rate Limits**: https://letsencrypt.org/docs/rate-limits/

---

## 🎯 Resumo Rápido

1. ✅ Acesse: https://dash.cloudflare.com/profile/api-tokens
2. ✅ Crie token com permissão "DNS - Edit" para innexar.app
3. ✅ Copie o token
4. ✅ Cole no arquivo `/projetos/traefik/.env` como `CF_DNS_API_TOKEN`
5. ✅ Execute: `docker compose up -d` no diretório traefik
6. ✅ Aguarde alguns minutos para o certificado ser gerado
7. ✅ Acesse: https://innexar.app

