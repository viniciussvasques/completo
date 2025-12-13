import re
import json
from typing import List, Dict, Any


def extract_actions_from_text(text: str) -> List[Dict[str, Any]]:
    """Extract <ACTION type="..."> JSON </ACTION> blocks from text and return list of dicts."""
    actions = []
    pattern = r'<ACTION\s+type="([^\"]+)">(.*?)</ACTION>'
    matches = re.findall(pattern, text, re.DOTALL)

    for action_type, payload in matches:
        parsed = None
        try:
            parsed = json.loads(payload.strip())
        except Exception:
            try:
                fixed = payload.strip().replace("'", '"')
                fixed = re.sub(r",\s*([}\]])", r"\1", fixed)
                parsed = json.loads(fixed)
            except Exception:
                # attempt to extract JSON-like substring
                js = re.search(r"(\{[\s\S]*\})", payload)
                if js:
                    try:
                        candidate = js.group(1).replace("'", '"')
                        candidate = re.sub(r",\s*([}\]])", r"\1", candidate)
                        parsed = json.loads(candidate)
                    except Exception:
                        parsed = None

        if parsed is None:
            continue

        if isinstance(parsed, dict):
            obj = {"type": action_type}
            obj.update(parsed)
            actions.append(obj)
        else:
            actions.append({"type": action_type, "data": parsed})

    return actions
