# 📊 Aumentar Quota do Domínio no Mailcow

## ⚠️ Problema: "mailbox_quota_left_exceeded"

O domínio está com a quota total esgotada (10GB usados de 10GB).

## ✅ Solução: Aumentar Quota do Domínio

### 1. Acesse o Mailcow
- URL: https://mail.innexar.app
- Login como administrador

### 2. Vá até a Configuração de Domínios
- **Configuration** → **Mail Setup** → **Domains**

### 3. Edite o Domínio

Clique em **"Edit"** no domínio que você quer ajustar (innexar.app ou mecanica365.com)

### 4. Aumente a Quota do Domínio

Encontre o campo **"Max. quota for domain"** ou **"Quota máxima do domínio"**

**Valores recomendados:**
- **50GB** (53687091200 bytes) - Para criar várias contas
- **100GB** (107374182400 bytes) - Para uso extensivo

### 5. Salvar
- Clique em **"Save"** ou **"Salvar"**

---

## 📋 Valores de Quota

### Converter GB para bytes:
- 10GB = 10737418240 bytes
- 20GB = 21474836480 bytes
- 50GB = 53687091200 bytes
- 100GB = 107374182400 bytes

### Fórmula:
```
GB × 1024 × 1024 × 1024 = bytes
```

---

## 🔍 Verificar Quota Atual

Após aumentar, você pode verificar:

```bash
curl -s -X GET "https://mail.innexar.app/api/v1/get/domain/all" \
  -H "X-API-Key: SUA_API_KEY" | \
  jq '.[] | select(.domain == "innexar.app") | {domain: .domain, quota_used: .quota_used_in_domain, max_quota: .max_quota_for_domain}'
```

---

## ✅ Depois de Aumentar a Quota

Execute o script novamente:

```bash
cd /projetos/mailcow
./criar_emails_empresa_auto.sh 40D18C-E74FDD-EC4F3F-EEE332-24B5E1 "Dhv@787475"
```

---

## 💡 Dica

Se você não quiser aumentar a quota do domínio, pode:
1. Deletar a conta existente que está usando muita quota
2. Ou reduzir a quota das contas existentes
3. Ou usar uma quota muito menor para as novas contas (ex: 100MB)

