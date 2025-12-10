# ⚡ Configuração Rápida - Registros DNS no Cloudflare

## 🎯 Acesse o Cloudflare

**URL:** https://dash.cloudflare.com  
**Domínio:** `innexar.app`  
**Seção:** DNS → Records

---

## 📝 Registros para Adicionar/Corrigir

### 1️⃣ MX Record
```
Type: MX
Name: @
Mail server: mail.innexar.app
Priority: 10
```

### 2️⃣ CNAME - autodiscover
```
Type: CNAME
Name: autodiscover
Target: mail.innexar.app
Proxy: OFF (cinza) ⚠️
```

### 3️⃣ CNAME - autoconfig
```
Type: CNAME
Name: autoconfig
Target: mail.innexar.app
Proxy: OFF (cinza) ⚠️
```

### 4️⃣ SRV - Autodiscover
```
Type: SRV
Name: _autodiscover._tcp
Service: _autodiscover
Proto: _tcp
Priority: 0
Weight: 0
Port: 443
Target: mail.innexar.app
```

### 5️⃣ TLSA - SMTP
```
Type: TLSA
Name: _25._tcp.mail
Content: 3 1 1 6a07b16327e92200b98a7348974530ffdea1ab98d616355665d4cf5ad049a3b4
```

### 6️⃣ TXT - DMARC
```
Type: TXT
Name: _dmarc
Content: v=DMARC1;p=quarantine;rua=mailto:dmarc@innexar.app;ruf=mailto:dmarc@innexar.app;fo=1;adkim=r;aspf=r
```

### 7️⃣ TXT - DKIM
```
Type: TXT
Name: dkim._domainkey
Content: v=DKIM1;k=rsa;t=s;s=email;p=MIIBIJANBgkqhkiG9WOBAQEFAAOCAQ8AMIIBCgKCAQEAmIxU55Vup5ZhS1702didu5R83n09jTFSCx4CIhKMuCuR63/UqhLgDuKxfKT0c13bdq9vCpoE1qK0rRS4wevhnrbS5/hIZ2+QmBqGUvfnl0sHaUETLhVyUiqueifD0E+WJSUAHMOseZNTjM2TKK/cn2frXASqPOnJTmoYk4hT8XtrMrxDV3u50VKDimvS7e5ryb6QPCESCIARbd/WHTgaUPwCgyzNimd1J0eywTDqMV9shYY3V5W1pSig+mnBSN3zi08o+LwPiWWXSBbp8PMiaPxFFLFOSc1qE6lKnbUAicleVYeV70LME5hzfYvysgJbTyCSxfwBsvzkdnSc3s1wIDAQAB
```

---

## ⚠️ IMPORTANTE

- **CNAMEs (autodiscover e autoconfig)**: Proxy deve estar **OFF** (cinza)
- **PTR Records**: Não configurar no Cloudflare! Contatar provedor do IP (99.network)
- **Aguarde propagação**: Pode levar alguns minutos até aparecer como correto no Mailcow

---

## ✅ Verificar Depois

Acesse: https://mail.innexar.app → Configuration → DNS

Todos devem ter ✅ verde!

