# Innexar AI Service v1.0

AI Platform service com suporte multi-provider LLM, RAG e parsing determinístico de ACTIONs.

## Funcionalidades

- **Multi-Provider LLM**: OpenAI, Anthropic, Google Gemini, Ollama
- **RAG Avançado**: Sistema completo de ingestão e busca semântica
- **Document Processing**: Suporte a PDF, DOCX, TXT, Markdown
- **Admin API**: Upload e gerenciamento de documentos via API
- **Action Parsing Determinístico**: Extração confiável de ações com temperature=0.0
- **Controle de Temperatura**: Automático baseado no contexto (ações vs conversação)
- **Health Checks**: Monitoramento de disponibilidade dos providers
- **Feature Flags**: Controle granular de funcionalidades
- **Structured Diagnostics**: Logging detalhado de latência e uso

## Quick Start

```bash
cd services/ai-service
pip install -r requirements.txt
cp env.example .env  # Configure suas chaves API
uvicorn app.main:app --host 0.0.0.0 --port 8002
```

## Configuração

Configure as seguintes variáveis de ambiente:

```bash
# LLM Providers
OPENAI_API_KEY=your_openai_key
ANTHROPIC_API_KEY=your_anthropic_key
GOOGLE_API_KEY=your_google_key

# RAG (Qdrant)
QDRANT_URL=http://localhost:6333
QDRANT_API_KEY=your_qdrant_key

# Ollama
OLLAMA_BASE_URL=http://localhost:11434
```

## Endpoints

### POST /v1/chat
Endpoint principal para chat com IA.

**Request:**
```json
{
  "message": "Crie um lead para João Silva",
  "context": {"user_id": 123},
  "session_id": "session_123",
  "force_low_temp": true,
  "provider": "openai",
  "max_tokens": 1000
}
```

**Parâmetros Importantes:**
- `force_low_temp`: Força temperature=0.0 para parsing determinístico de ações
- `provider`: Provider específico (opcional, auto-seleciona o melhor disponível)

**Controle Determinístico:**
- Quando `force_low_temp=true`: temperature=0.0 (determinístico para ações)
- Quando `false`: temperature=0.7 (criativo para conversação)
- Actions são sempre parseadas deterministicamente via regex

**Response:**
```json
{
  "response": "Vou criar um lead para João Silva...",
  "actions": [
    {
      "type": "create_lead",
      "data": {
        "name": "João Silva",
        "email": "joao@exemplo.com"
      }
    }
  ],
  "session_id": "session_123",
  "diagnostics": {
    "temperature_used": 0.0,
    "latency_ms": 1250.5,
    "usage": {"total_tokens": 150}
  },
  "model_used": "gpt-4o-mini",
  "rag_context": {
    "documents": [...],
    "context": "..."
  }
}
```

### POST /v1/parse-actions
Parse de ações sem gerar resposta LLM.

### GET /v1/health
Health check com status dos providers.

## Observabilidade & Monitoramento

### Métricas Prometheus

O serviço expõe métricas detalhadas em `/metrics`:

```bash
# Principais métricas
ai_service_requests_total{method, endpoint, status}  # Total de requests
ai_service_request_duration_seconds{method, endpoint} # Latência
ai_service_provider_requests_total{provider, model}   # Uso de providers
ai_service_rag_searches_total{status}                 # Buscas RAG
ai_service_action_parses_total{result}                # Parsing de ações
```

### Monitoramento

#### Health Checks
- **GET /health**: Status básico do serviço
- **GET /metrics**: Métricas detalhadas Prometheus
- Health checks automáticos via Docker

#### Scripts de Monitoramento

```bash
# Verificar status do sistema
python scripts/monitor_system.py

# Diagnóstico completo
python scripts/diagnose_system.py

# Monitoramento contínuo
python scripts/monitor_system.py --continuous --interval 30
```

### Alertas

O sistema gera alertas automáticos para:
- **CRÍTICO**: Serviço indisponível, nenhum provider ativo
- **AVISO**: Resposta lenta, poucos providers, RAG indisponível

## Tests

```bash
pip install pytest
pytest tests/
```

**Testes Incluídos:**
- Parsing determinístico de ações
- Controle de temperatura
- Gerenciamento de providers
- Integração de API completa
- Validação de configuração
- Testes de ação

## Exemplos

Veja `examples.py` para demonstrações práticas:

```bash
python examples.py
```

Inclui exemplos de:
- Parsing de ações determinístico
- Uso do provider manager
- Busca RAG

## RAG System

### Document Ingestion

O sistema suporta ingestão de vários tipos de documentos:

- **PDF**: Extração de texto completo
- **DOCX**: Processamento de documentos Word
- **TXT/MD**: Arquivos de texto simples
- **Chunking**: Divisão inteligente em chunks com sobreposição
- **Metadata**: Rastreamento de fonte, tipo e timestamps

### API de Administração

#### Upload de Documentos
```bash
curl -X POST "http://localhost:8000/api/v1/admin/upload" \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN" \
  -F "file=@document.pdf" \
  -F 'metadata={"category": "manual", "version": "1.0"}'
```

#### Listar Documentos
```bash
curl -H "Authorization: Bearer YOUR_ADMIN_TOKEN" \
  "http://localhost:8000/api/v1/admin/documents"
```

#### Estatísticas do Sistema
```bash
curl -H "Authorization: Bearer YOUR_ADMIN_TOKEN" \
  "http://localhost:8000/api/v1/admin/stats"
```

### Scripts de Linha de Comando

#### Ingestão de Documentos
```bash
# Arquivo único
python scripts/ingest_documents.py document.pdf --category manual

# Diretório completo
python scripts/ingest_documents.py /path/to/docs --recursive --metadata '{"source": "docs"}'

# Forçar reprocessamento
python scripts/ingest_documents.py document.pdf --force
```

#### Status do Sistema
```bash
python scripts/rag_status.py
```

### Configuração

Variáveis de ambiente para RAG:

```bash
# Qdrant
QDRANT_URL=http://localhost:6333
QDRANT_API_KEY=your_qdrant_key

# Admin API
ADMIN_API_TOKEN=your_secure_token
```

## Architecture

- **providers/**: Adaptadores para diferentes LLMs
- **rag/**: Serviço de busca semântica
- **actions.py**: Parser determinístico de ACTIONs
- **schemas/**: Modelos Pydantic para requests/responses

## Migration Notes

Este serviço substituirá gradualmente o sistema atual. Durante a migração:

1. Mantenha compatibilidade com endpoints existentes
2. Use feature flags para controle gradual
3. Teste extensivamente antes de remover código antigo
