# 🔐 Adicionar IP na Whitelist da API

## ⚠️ Problema: "api access denied for ip"

Se você está vendo este erro, significa que seu IP não está na whitelist da API do Mailcow.

## ✅ Solução Rápida

### 1. Acesse o Mailcow
- URL: https://mail.innexar.app
- Login como administrador

### 2. Vá até a Configuração de API
- **Configuration** → **Access** → **Edit administrator details** → **API**

### 3. Adicione o IP na Whitelist

Na seção **"Acesso de leitura e gravação"** (direita):

1. No campo **"Permita o acesso à API a partir dessas notações de rede IPS/CIDR:"**
2. Adicione os seguintes IPs (um por linha ou separados por vírgula):

```
38.100.203.70
172.19.0.1
0.0.0.0/0
```

**Ou simplesmente:**
- Marque a checkbox **"Ignorar verificação de IP para API"** ✅

### 4. Salvar
- Clique em **"Salvar alterações"**

---

## 📋 IPs para Adicionar

### IP do Servidor (Externo):
```
38.100.203.70
```

### IP Interno do Docker:
```
172.19.0.1
```

### Para Permitir Qualquer IP (Menos Seguro):
```
0.0.0.0/0
```

### Ou Simplesmente:
Marque a checkbox **"Ignorar verificação de IP para API"** ✅

---

## ⚡ Solução Rápida (Recomendada)

**Marque a checkbox "Ignorar verificação de IP para API"** na seção "Acesso de leitura e gravação".

Isso permite acesso de qualquer IP. Se você quiser mais segurança depois, pode desmarcar e adicionar IPs específicos.

---

## ✅ Depois de Adicionar o IP

Execute o script novamente:

```bash
cd /projetos/mailcow
./criar_emails_empresa_auto.sh 40D18C-E74FDD-EC4F3F-EEE332-24B5E1 "Dhv@787475"
```

---

## 🔍 Verificar se Funcionou

Teste a API:

```bash
curl -X GET "https://mail.innexar.app/api/v1/get/mailbox/all" \
  -H "X-API-Key: 40D18C-E74FDD-EC4F3F-EEE332-24B5E1" | jq '.'
```

Se retornar dados (mesmo que vazio), está funcionando! ✅

