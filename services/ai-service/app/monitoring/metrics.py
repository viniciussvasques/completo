"""
Prometheus metrics for AI Service
"""
from prometheus_client import Counter, Histogram, Gauge, CollectorRegistry, generate_latest
import time
from typing import Optional
from app.core.config import settings

# Create registry
registry = CollectorRegistry()

# Request metrics
REQUEST_COUNT = Counter(
    'ai_service_requests_total',
    'Total number of requests',
    ['method', 'endpoint', 'status'],
    registry=registry
)

REQUEST_LATENCY = Histogram(
    'ai_service_request_duration_seconds',
    'Request duration in seconds',
    ['method', 'endpoint'],
    registry=registry
)

# AI Provider metrics
PROVIDER_REQUESTS = Counter(
    'ai_service_provider_requests_total',
    'Total requests to AI providers',
    ['provider', 'model', 'status'],
    registry=registry
)

PROVIDER_LATENCY = Histogram(
    'ai_service_provider_request_duration_seconds',
    'Provider request duration',
    ['provider', 'model'],
    registry=registry
)

PROVIDER_TOKENS = Counter(
    'ai_service_provider_tokens_total',
    'Total tokens used by providers',
    ['provider', 'model', 'type'],  # type: prompt, completion
    registry=registry
)

# RAG metrics
RAG_SEARCHES = Counter(
    'ai_service_rag_searches_total',
    'Total RAG searches performed',
    ['status'],
    registry=registry
)

RAG_DOCUMENTS = Gauge(
    'ai_service_rag_documents_total',
    'Total documents in RAG system',
    registry=registry
)

RAG_CHUNKS = Gauge(
    'ai_service_rag_chunks_total',
    'Total chunks in RAG system',
    registry=registry
)

# Action parsing metrics
ACTION_PARSES = Counter(
    'ai_service_action_parses_total',
    'Total action parsing attempts',
    ['result'],  # success, failed, no_actions
    registry=registry
)

ACTIONS_FOUND = Counter(
    'ai_service_actions_found_total',
    'Total actions found in responses',
    ['action_type'],
    registry=registry
)

# Error metrics
ERRORS = Counter(
    'ai_service_errors_total',
    'Total errors by type',
    ['error_type', 'endpoint'],
    registry=registry
)

# System health
LAST_HEALTH_CHECK = Gauge(
    'ai_service_last_health_check',
    'Timestamp of last health check',
    registry=registry
)

PROVIDERS_AVAILABLE = Gauge(
    'ai_service_providers_available',
    'Number of available providers',
    registry=registry
)


class MetricsMiddleware:
    """Middleware to collect request metrics"""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)

        start_time = time.time()
        method = scope["method"]
        path = scope["path"]

        # Create response wrapper to capture status
        response_status = [200]  # Default

        async def wrapped_send(message):
            if message["type"] == "http.response.start":
                response_status[0] = message["status"]
            await send(message)

        try:
            await self.app(scope, receive, wrapped_send)

            # Record metrics
            REQUEST_COUNT.labels(
                method=method,
                endpoint=path,
                status=response_status[0]
            ).inc()

            REQUEST_LATENCY.labels(
                method=method,
                endpoint=path
            ).observe(time.time() - start_time)

        except Exception as e:
            # Record error
            REQUEST_COUNT.labels(
                method=method,
                endpoint=path,
                status=500
            ).inc()

            ERRORS.labels(
                error_type=type(e).__name__,
                endpoint=path
            ).inc()

            raise


def record_provider_request(provider: str, model: str, status: str,
                          latency: Optional[float] = None,
                          tokens_used: Optional[dict] = None):
    """Record AI provider request metrics"""
    PROVIDER_REQUESTS.labels(provider=provider, model=model, status=status).inc()

    if latency is not None:
        PROVIDER_LATENCY.labels(provider=provider, model=model).observe(latency)

    if tokens_used:
        for token_type, count in tokens_used.items():
            PROVIDER_TOKENS.labels(
                provider=provider,
                model=model,
                type=token_type
            ).inc(count)


def record_rag_search(status: str):
    """Record RAG search metrics"""
    RAG_SEARCHES.labels(status=status).inc()


def record_action_parse(result: str, actions_found: Optional[list] = None):
    """Record action parsing metrics"""
    ACTION_PARSES.labels(result=result).inc()

    if actions_found:
        for action in actions_found:
            action_type = action.get('type', 'unknown')
            ACTIONS_FOUND.labels(action_type=action_type).inc()


def update_health_metrics():
    """Update health-related metrics"""
    from app.core.providers.provider_manager import provider_manager
    from app.rag.vector_store import VectorStore

    LAST_HEALTH_CHECK.set(time.time())

    # Count available providers
    available_providers = len(provider_manager.get_available_providers())
    PROVIDERS_AVAILABLE.set(available_providers)

    # Update RAG metrics
    try:
        vector_store = VectorStore()
        stats = vector_store.get_stats()
        if stats.get('available'):
            # Note: These would need actual collection stats from Qdrant
            # For now, we'll set placeholders
            RAG_DOCUMENTS.set(0)  # Would need to implement document counting
            RAG_CHUNKS.set(0)     # Would need to implement chunk counting
    except Exception:
        pass


def get_metrics() -> str:
    """Get metrics in Prometheus format"""
    return generate_latest(registry).decode('utf-8')
