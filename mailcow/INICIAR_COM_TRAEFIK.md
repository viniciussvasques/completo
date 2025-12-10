# 🚀 Iniciar Mailcow com Traefik

## ✅ Configuração Completa

O Mailcow já está configurado para usar o Traefik como proxy reverso:

- ✅ **Let's Encrypt desabilitado** no Mailcow (Traefik gerencia certificados)
- ✅ **Portas internas** configuradas (8080/8443)
- ✅ **Labels do Traefik** configuradas no `docker-compose.override.yml`
- ✅ **Rede traefik-network** configurada

## 🚀 Iniciar o Mailcow

```bash
cd /projetos/mailcow
docker compose pull
docker compose up -d
```

Aguarde alguns minutos para inicializar. Acompanhe os logs:

```bash
docker compose logs -f nginx-mailcow
```

## 🔍 Verificar Status

```bash
# Ver containers do Mailcow
docker compose ps

# Ver logs
docker compose logs -f

# Verificar se está na rede do Traefik
docker network inspect traefik-network | grep -A 5 nginx-mailcow
```

## 🌐 Acessar o Mailcow

Após iniciar, o Mailcow estará acessível via:
- **URL**: `https://mail.innexar.app`
- O Traefik gerencia automaticamente o certificado SSL

## ⚙️ Configurações Aplicadas

### mailcow.conf
- `SKIP_LETS_ENCRYPT=y` - Traefik gerencia certificados
- `HTTP_PORT=8080` - Porta interna HTTP
- `HTTPS_PORT=8443` - Porta interna HTTPS

### docker-compose.override.yml
- Labels do Traefik para roteamento
- Conectado à rede `traefik-network`
- Portas não expostas diretamente (proxy via Traefik)

## 📧 Próximos Passos

1. **Configurar DNS** (antes de usar):
   - Registros A/AAAA para `mail.innexar.app`
   - Registro MX para `innexar.app`
   - Registros TXT (SPF)

2. **Acessar o painel**:
   - URL: `https://mail.innexar.app`
   - Usuário: `admin`
   - Senha: `moohoo` (altere no primeiro acesso)

3. **Criar conta de email**:
   - Vá em **Configuration** → **Mailboxes**
   - Crie: `comercial@innexar.app`

4. **Configurar o site**:
   - Adicione as credenciais SMTP no `.env` do site
   - Reinicie o site: `docker compose restart` no diretório do site

