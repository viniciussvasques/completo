# Traefik com SSL Wildcard para innexar.app

## Configuração Inicial

### 1. Obter credenciais do Cloudflare

Para gerar certificados wildcard (*.innexar.app), você precisa de credenciais do Cloudflare:

1. Acesse: https://dash.cloudflare.com/profile/api-tokens
2. Clique em "Create Token"
3. Use o template "Edit zone DNS" ou crie um token personalizado com:
   - Permissões: Zone - DNS - Edit
   - Zone Resources: Include - All zones (ou apenas innexar.app)
4. Copie o token gerado

**OU** use a API Key global (menos seguro, mas mais simples):
1. Acesse: https://dash.cloudflare.com/profile/api-tokens
2. Na seção "API Keys", copie a "Global API Key"
3. Use o email da sua conta Cloudflare

### 2. Configurar variáveis de ambiente

Copie o arquivo de exemplo e edite:

```bash
cp .env.example .env
nano .env
```

Preencha:
- `CF_API_EMAIL`: Email da sua conta Cloudflare
- `CF_API_KEY`: Token ou Global API Key do Cloudflare
- `TRAEFIK_DASHBOARD_AUTH`: Hash de autenticação para o dashboard (opcional)

Para gerar o hash de autenticação:
```bash
echo $(htpasswd -nb admin sua-senha) | sed -e s/\\$/\\$\\$/g
```

### 3. Iniciar o Traefik

```bash
cd /projetos/traefik
docker compose up -d
```

### 4. Reiniciar o site

```bash
cd /projetos/site-innexar
docker compose down
docker compose up -d
```

## Verificar Status

```bash
# Logs do Traefik
docker logs traefik -f

# Verificar certificados
ls -la acme/

# Status dos containers
docker ps | grep -E "(traefik|innexar)"
```

## Acessos

- Site: https://innexar.app
- Site (www): https://www.innexar.app (redireciona para innexar.app)
- Dashboard Traefik: https://traefik.innexar.app (se configurado)

## Troubleshooting

Se o certificado não for gerado:

1. Verifique os logs: `docker logs traefik`
2. Verifique se o DNS está apontando corretamente
3. Verifique as credenciais do Cloudflare no arquivo .env
4. Aguarde alguns minutos (DNS challenge pode demorar)

