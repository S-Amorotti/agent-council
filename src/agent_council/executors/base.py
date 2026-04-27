from __future__ import annotations

from typing import Dict, Protocol, runtime_checkable


@runtime_checkable
class Executor(Protocol):
    """Interface that all sandbox executors must satisfy."""

    def execute(self, code: str, requirements: str) -> Dict[str, object]:
        """Run *code* and return {"success": bool, "output": str}."""
        ...
