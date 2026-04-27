from __future__ import annotations

from typing import Dict


class NoopExecutor:
    """No-op executor — for research-only missions that produce no runnable code."""

    def execute(self, code: str, requirements: str) -> Dict[str, object]:
        return {"success": True, "output": "Execution skipped (noop executor)."}
