import httpx
import os
import time
import uuid


def test_create_lead_and_schedule_meeting():
    backend_base = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")
    # Create lead
    payload = {
        "name": "E2E Lead",
        "email": f"e2e.lead+{uuid.uuid4().hex[:6]}@example.com",
        "phone": "+5511999991111",
        "company": "E2E Co",
        "message": "Lead para teste E2E",
        "source": "tests"
    }

    r = httpx.post(f"{backend_base}/api/ai/create-lead", json=payload, timeout=15.0)
    assert r is not None
    assert r.status_code == 200
    data = r.json()
    assert data.get("success") is True
    contact_id = data.get("contact_id")
    assert contact_id is not None

    # Schedule meeting for contact
    sched_payload = {
        "contact_id": contact_id,
        "preferred_date": "2025-12-25T10:00:00",
        "topic": "Apresentação E2E",
        "notes": "Teste de integração"
    }

    r2 = httpx.post(f"{backend_base}/api/ai/schedule-meeting", json=sched_payload, timeout=15.0)
    assert r2 is not None
    assert r2.status_code == 200
    data2 = r2.json()
    assert data2.get("success") is True
    assert data2.get("activity_id") is not None


def test_update_session_and_create_quote():
    backend_base = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")
    session_id = str(uuid.uuid4())
    test_email = f"e2e.quote+{uuid.uuid4().hex[:6]}@example.com"

    # Ensure there is a contact for that email
    lead_payload = {
        "name": "E2E Quote",
        "email": test_email,
        "phone": "+5511999992222",
        "company": "E2E Quote Co",
        "message": "Lead para quote",
        "source": "tests"
    }
    r_lead = httpx.post(f"{backend_base}/api/ai/create-lead", json=lead_payload, timeout=15.0)
    assert r_lead.status_code == 200

    # Update session collected_data with email and set state to orcamento
    update_payload = {
        "session_id": session_id,
        "new_state": "orcamento",
        "collected_data": {"email": test_email, "name": "E2E Quote"}
    }

    # FastAPI will treat simple args as query/form parameters; send as params
    r_up = httpx.post(f"{backend_base}/api/ai/update-session-state", params=update_payload, timeout=15.0)
    assert r_up is not None
    assert r_up.status_code == 200

    # Create quote
    quote_payload = {
        "session_id": session_id,
        "project_description": "Projeto de teste E2E para orcamento",
        "budget_range": "10000-20000",
        "timeline": "2 meses"
    }

    r_q = httpx.post(f"{backend_base}/api/ai/create-quote", json=quote_payload, timeout=15.0)
    assert r_q is not None
    assert r_q.status_code == 200
    data_q = r_q.json()
    assert data_q.get("success") is True
    assert data_q.get("opportunity_id") is not None
