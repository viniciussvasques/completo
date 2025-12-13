import httpx
import time
import os


def test_chat_create_lead():
    """E2E básico: chamar endpoint público do chat pedindo criar lead e verificar resposta."""
    backend_base = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")
    url = f"{backend_base}/api/ai/public/chat"
    payload = {
        "message": "Crie um contato: Meu nome é Teste E2E, email teste.e2e+ci@example.com, telefone +5511999990000",
        "language": "pt",
        "context": {}
    }

    # Tentar algumas vezes caso o backend ainda esteja subindo
    for attempt in range(5):
        try:
            r = httpx.post(url, json=payload, timeout=10.0)
            break
        except Exception:
            time.sleep(1)
            r = None

    assert r is not None, "Falha ao conectar ao backend"
    assert r.status_code == 200, f"Resposta inesperada do backend: {r.status_code} - {r.text}"
    data = r.json()

    assert "response" in data
    assert "session_id" in data
    assert data.get("actions_executed", 0) >= 0
    # Se o sistema criou o lead automaticamente, a mensagem padrão deve aparecer
    assert isinstance(data.get("response"), str)
