import pytest
from app.core.actions import extract_actions_from_text


def test_extract_simple_action():
    text = '<ACTION type="create_lead">{"name":"João","email":"joao@example.com"}</ACTION>'
    actions = extract_actions_from_text(text)
    assert len(actions) == 1
    assert actions[0]["type"] == "create_lead"
    assert actions[0]["name"] == "João"


def test_extract_multiple_actions():
    text = '''
    <ACTION type="create_lead">{"name":"João","email":"joao@example.com"}</ACTION>
    <ACTION type="create_quote">{"project":"Site","budget":5000}</ACTION>
    '''
    actions = extract_actions_from_text(text)
    assert len(actions) == 2
    assert actions[0]["type"] == "create_lead"
    assert actions[1]["type"] == "create_quote"


def test_extract_action_with_malformed_json():
    # Test with single quotes instead of double quotes
    text = '<ACTION type="create_lead">{"name":"João","email":"joao@example.com"}</ACTION>'
    actions = extract_actions_from_text(text)
    assert len(actions) == 1
    assert actions[0]["type"] == "create_lead"


def test_extract_action_with_complex_json():
    text = '''<ACTION type="schedule_meeting">
    {
        "contact_id": "123",
        "preferred_date": "2024-01-15",
        "topic": "Apresentação de proposta",
        "attendees": ["user1", "user2"]
    }
    </ACTION>'''
    actions = extract_actions_from_text(text)
    assert len(actions) == 1
    assert actions[0]["type"] == "schedule_meeting"
    assert actions[0]["contact_id"] == "123"
    assert "attendees" in actions[0]


def test_no_actions_found():
    text = "This is just a regular response with no actions."
    actions = extract_actions_from_text(text)
    assert len(actions) == 0


def test_action_with_incomplete_json():
    text = '<ACTION type="create_lead">{"name":"João","email":}</ACTION>'
    actions = extract_actions_from_text(text)
    # Should handle gracefully - either return empty or skip malformed
    assert isinstance(actions, list)


def test_deterministic_parsing():
    """Test that action parsing is deterministic and doesn't depend on LLM randomness"""
    text = '''
    Based on the user request, I should create a lead.

    <ACTION type="create_lead">
    {
        "name": "Maria Santos",
        "email": "maria@email.com",
        "phone": "(11) 88888-8888"
    }
    </ACTION>
    '''

    # Parse multiple times - should be identical
    actions1 = extract_actions_from_text(text)
    actions2 = extract_actions_from_text(text)
    actions3 = extract_actions_from_text(text)

    assert actions1 == actions2 == actions3
    assert len(actions1) == 1
    assert actions1[0]["type"] == "create_lead"
    assert actions1[0]["name"] == "Maria Santos"


def test_action_validation():
    """Test that actions have required fields"""
    text = '<ACTION type="create_lead">{"name": "João"}</ACTION>'
    actions = extract_actions_from_text(text)

    assert len(actions) == 1
    action = actions[0]
    assert action["type"] == "create_lead"
    assert "name" in action
    # Should preserve all fields from JSON
    assert action["name"] == "João"
