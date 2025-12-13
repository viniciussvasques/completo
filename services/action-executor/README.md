# Action Executor Service

Serviço de execução de ações baseado em filas com auditoria completa e suporte a dry-run.

## Funcionalidades

- **Queue-based Execution**: Processamento assíncrono via Redis
- **Dry-run Mode**: Simulação segura de execuções
- **Audit Logging**: Registro completo de todas as tentativas
- **Action Executors**: Implementações específicas por tipo de ação
- **Health Monitoring**: Status e métricas em tempo real

## Ações Suportadas

### CREATE_LEAD
Criação de leads no CRM
```json
{
  "type": "create_lead",
  "data": {
    "name": "João Silva",
    "email": "joao@email.com",
    "phone": "(11) 99999-9999",
    "company": "Empresa XYZ",
    "message": "Interessado em desenvolvimento web"
  }
}
```

### CREATE_QUOTE
Criação de orçamentos
```json
{
  "type": "create_quote",
  "data": {
    "project_description": "Sistema de gestão",
    "budget_range": "50k-100k",
    "timeline": "3 meses",
    "session_id": "session_123"
  }
}
```

### SCHEDULE_MEETING
Agendamento de reuniões
```json
{
  "type": "schedule_meeting",
  "data": {
    "contact_id": "123",
    "preferred_date": "2024-01-15",
    "topic": "Apresentação de proposta"
  }
}
```

## Quick Start

```bash
cd services/action-executor
docker-compose up -d
```

Ou localmente:

```bash
pip install -r requirements.txt
cp env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8003
```

## Endpoints

### POST /api/v1/queue
Enfileira uma ação para execução
```json
{
  "action": {
    "id": "action_123",
    "type": "create_lead",
    "data": {"name": "João"}
  },
  "mode": "dry_run",
  "priority": 0
}
```

### GET /api/v1/health
Health check com métricas

### GET /api/v1/stats
Estatísticas de execução

### GET /api/v1/logs/recent
Logs de auditoria recentes

### POST /api/v1/test-action
Cria uma ação de teste

## Modos de Execução

### DRY_RUN (Padrão)
- Simula execução sem efeitos colaterais
- Registra no audit log
- Seguro para testes

### REQUIRE_CONFIRMATION
- Executa apenas com confirmação explícita
- TODO: Implementar sistema de confirmação

### AUTO
- Execução automática (desabilitado por padrão)
- Requer flag de segurança habilitada

## Auditoria

Todas as execuções são registradas em:
- **Arquivo JSONL**: `logs/audit_YYYY-MM-DD.jsonl`
- **Estrutura sanitizada**: Dados sensíveis mascarados
- **Métricas**: Contadores de sucesso/erro por tipo

## Segurança

- **Dry-run por padrão**: Previne execuções acidentais
- **Validação de dados**: Schema validation obrigatória
- **Audit trail completo**: Rastreabilidade total
- **Feature flags**: Controle granular de funcionalidades

## Integração com AI Service

O Action Executor é chamado pelo AI Service quando ações são detectadas:

```
AI Service → Detecta ação → Enfileira no Executor → Retorna confirmação
```

## Desenvolvimento

### Adicionar novo tipo de ação:

1. Adicionar `ActionType` em `schemas.py`
2. Criar executor em `action_executors.py`
3. Registrar no dicionário `EXECUTORS`

### Testes:

```bash
# Testar ação
curl -X POST http://localhost:8003/api/v1/test-action

# Ver logs
curl http://localhost:8003/api/v1/logs/recent

# Ver estatísticas
curl http://localhost:8003/api/v1/stats
```

## Produção

- **Redis persistente**: Configure volumes para Redis
- **Logs rotativos**: Implementar rotação automática
- **Monitoramento**: Integração com Prometheus/Grafana
- **Backup**: Estratégia de backup para audit logs
