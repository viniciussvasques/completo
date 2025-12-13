# AI Architecture Migration Guide

Este guia explica como migrar do sistema de IA legado para a nova arquitetura modular com ai-service e action-executor.

## 📋 Visão Geral da Migração

### Sistema Atual (Legacy)
- IA integrada diretamente no backend CRM
- Execução direta de ações no código
- call_ai_api() chama providers diretamente
- Sem isolamento de segurança

### Novo Sistema (Target)
- **ai-service**: Microserviço dedicado para IA
- **action-executor**: Queue-based execution com audit
- Comunicação via HTTP APIs
- Segurança e observabilidade aprimoradas

## 🚀 Etapas da Migração

### Pré-requisitos

1. **Deploy dos Novos Serviços**
   ```bash
   # No diretório do projeto
   cd services/ai-service && docker-compose up -d
   cd ../action-executor && docker-compose up -d
   ```

2. **Configure APIs**
   - Configure chaves API (OpenAI, Anthropic, Google) no ai-service
   - Configure Qdrant para RAG (opcional)

### Fase 1: Migração Parcial (AI Service Only)

1. **Habilite ai-service no backend:**
   ```bash
   # Adicione ao seu .env
   USE_AI_SERVICE=true
   USE_ACTION_EXECUTOR=false
   FALLBACK_TO_LEGACY=true
   ```

2. **Teste a integração:**
   ```bash
   # Teste via API
   curl -X GET "http://your-backend/api/migration/status" \
        -H "Authorization: Bearer YOUR_TOKEN"
   ```

3. **Verifique logs:**
   - Procure por "Using NEW architecture" nos logs do backend
   - Monitore erros e fallbacks

### Fase 2: Migração Completa (Full Architecture)

1. **Habilite action-executor:**
   ```bash
   # Atualize .env
   USE_AI_SERVICE=true
   USE_ACTION_EXECUTOR=true
   ENABLE_ACTION_CONFIRMATION=true  # Modo seguro
   ```

2. **Teste execuções:**
   ```bash
   # Verifique queue do action-executor
   curl http://action-executor:8003/api/v1/health
   ```

3. **Monitore auditoria:**
   ```bash
   # Veja logs de auditoria
   curl http://action-executor:8003/api/v1/logs/recent
   ```

### Fase 3: Produção (Safe Mode Off)

1. **Desabilite confirmações:**
   ```bash
   ENABLE_ACTION_CONFIRMATION=false
   ```

2. **Desabilite fallback:**
   ```bash
   FALLBACK_TO_LEGACY=false
   ```

3. **Monitoramento contínuo:**
   - Dashboard de métricas
   - Alertas de erro
   - Auditoria regular

## 🔧 Configuração

### Variáveis de Ambiente

```bash
# Feature Flags
USE_AI_SERVICE=true                    # Usa ai-service
USE_ACTION_EXECUTOR=true               # Usa action-executor
ENABLE_ACTION_CONFIRMATION=true        # Confirmação obrigatória

# URLs dos Serviços
AI_SERVICE_URL=http://ai-service:8000
ACTION_EXECUTOR_URL=http://action-executor:8000

# Segurança
FALLBACK_TO_LEGACY=true               # Fallback em caso de erro
LOG_MIGRATION_EVENTS=true             # Logs detalhados
```

### Docker Compose

Os novos serviços estão comentados no docker-compose.yml. Para habilitar:

1. Descomente as seções `ai-service`, `action-executor`, e `qdrant`
2. Execute `docker-compose up -d`

## 📊 Monitoramento

### Endpoints de Status

```bash
# Status da migração
GET /api/migration/status

# Teste de serviços
POST /api/migration/test-services

# Estatísticas do executor
GET /api/action-executor/stats
```

### Logs Importantes

- **Backend**: Procure "Using NEW architecture" vs "Using LEGACY architecture"
- **ai-service**: Logs de geração e parsing
- **action-executor**: Logs de queue e execução

## 🔒 Segurança

### Modo Dry-run
- Por padrão, ações são simuladas (não executadas)
- Logs mostram o que *seria* executado
- Seguro para testes

### Confirmação de Ações
- Quando habilitado, ações requerem aprovação
- Frontend mostra modal de confirmação
- Controle granular por tipo de ação

### Auditoria Completa
- Todas as tentativas são logadas
- Dados sensíveis mascarados
- Rastreabilidade completa

## 🚨 Rollback

Se algo der errado:

1. **Desabilite novos serviços:**
   ```bash
   USE_AI_SERVICE=false
   USE_ACTION_EXECUTOR=false
   ```

2. **Verifique se fallback está ativo:**
   ```bash
   FALLBACK_TO_LEGACY=true
   ```

3. **Monitore recuperação automática**

## 🧪 Testes

### Teste Manual

1. **Chat normal:** Deve funcionar igual
2. **Criação de leads:** Deve ser enfileirada (não executada imediatamente)
3. **Confirmações:** Deve aparecer modal quando habilitado

### Teste Automatizado

```bash
# Testa ai-service
cd services/ai-service && python -m pytest tests/

# Testa action-executor
cd ../action-executor && python -m pytest tests/
```

## 📈 Benefícios Alcançados

- ✅ **Segurança:** Execução isolada de ações
- ✅ **Observabilidade:** Audit trail completo
- ✅ **Escalabilidade:** Serviços independentes
- ✅ **Manutenibilidade:** Código modular
- ✅ **Determinismo:** Parsing consistente de ações
- ✅ **Fallback:** Sistema legado como backup

## 🔄 Próximos Passos

Após migração completa:

1. **Frontend:** Adicionar confirmações de ações
2. **Admin UI:** Dashboard de auditoria
3. **Monitoring:** Métricas e alertas
4. **Performance:** Otimização de cache e queue
