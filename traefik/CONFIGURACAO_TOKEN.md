# ✅ Configuração Correta do Token Cloudflare

## Permissões Necessárias

Para o Traefik gerar certificados SSL wildcard, você precisa de:

### Permissão Correta:
- **Zone** → **DNS** → **Edit** ✅

### Permissão Incorreta:
- **Zone** → **Zone** → **Edit** ❌ (não é suficiente)

## Passo a Passo na Tela do Cloudflare

### 1. Token Name
- Nome: `Traefik DNS Challenge` (ou qualquer nome que preferir)

### 2. Permissions (Permissões)
**Remova a linha "Zone → Zone → Edit"** e configure assim:

1. Clique no **X** para remover a linha "Zone → Zone → Edit"
2. Na linha "Zone → DNS → Read", mude para:
   - Primeiro dropdown: **Zone**
   - Segundo dropdown: **DNS** 
   - Terceiro dropdown: **Edit** (não "Read")
3. Se não aparecer a linha correta, clique em **"+ Add more"** e adicione:
   - **Zone** → **DNS** → **Edit**

### 3. Zone Resources (Recursos da Zona)
Mude de "All zones" para a zona específica:

1. Primeiro dropdown: **Include** (já está correto)
2. Segundo dropdown: Mude de **"All zones"** para **"Specific zone"**
3. Selecione: **innexar.app**

### 4. Client IP Address Filtering
- Pode deixar vazio (sem restrições de IP)

### 5. TTL (Time To Live)
- Pode deixar vazio (token sem expiração)
- OU defina uma data de expiração se preferir

### 6. Criar o Token
1. Clique em **"Continue to summary"**
2. Revise as permissões
3. Clique em **"Create Token"**
4. **COPIE O TOKEN IMEDIATAMENTE** (só aparece uma vez!)

## Resumo Visual

```
Token name: Traefik DNS Challenge
├─ Permissions:
│  └─ Zone → DNS → Edit ✅
├─ Zone Resources:
│  └─ Include → Specific zone → innexar.app ✅
├─ Client IP: (vazio) ✅
└─ TTL: (vazio) ✅
```

## Depois de Criar

1. Copie o token completo
2. Execute no servidor:
   ```bash
   cd /projetos/traefik
   ./configurar.sh
   ```
3. Ou edite manualmente:
   ```bash
   nano .env
   ```
   Adicione:
   ```
   CF_DNS_API_TOKEN=seu-token-aqui
   ```

