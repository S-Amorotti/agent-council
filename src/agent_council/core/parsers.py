from __future__ import annotations

import json
import re
from typing import Dict, Tuple


def extract_blocks(text: str) -> Tuple[str, str, bool]:
    """Return (code, requirements, has_code) from fenced markdown blocks."""
    req_match = re.search(r"```requirements\s*\n(.*?)\n```", text, re.DOTALL | re.IGNORECASE)
    reqs = req_match.group(1).strip() if req_match else ""

    code_match = re.search(r"```python\s*\n(.*?)\n```", text, re.DOTALL | re.IGNORECASE)
    if code_match:
        return code_match.group(1), reqs, True
    return text, reqs, False


def parse_validator_json(text: str) -> Dict:
    """Robustly extract {approved, critique} JSON from validator output."""
    fence_match = re.search(r"```json\s*(\{.*?\})\s*```", text, re.DOTALL | re.IGNORECASE)
    candidate = None
    if fence_match:
        candidate = fence_match.group(1)
    else:
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            candidate = text[start : end + 1]

    if candidate:
        try:
            return json.loads(candidate)
        except Exception:
            pass

    return {"approved": False, "critique": text.strip()}
