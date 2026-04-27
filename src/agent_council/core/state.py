from __future__ import annotations

import datetime
from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class AgentState:
    status: str = "idle"
    log: List[Dict[str, str]] = field(default_factory=list)
    tokens: int = 0


class MissionState:
    """Holds all live state for a single mission run."""

    def __init__(self, agent_ids: List[str]) -> None:
        self.is_running = False
        self.logs: List[str] = []
        self.agents: Dict[str, AgentState] = {aid: AgentState() for aid in agent_ids}

    # ------------------------------------------------------------------
    def to_dict(self) -> Dict[str, Any]:
        return {
            "is_running": self.is_running,
            "logs": self.logs,
            "agents": {
                aid: {"status": s.status, "log": s.log, "tokens": s.tokens}
                for aid, s in self.agents.items()
            },
        }

    def log_system(self, msg: str) -> None:
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        self.logs.append(f"[{ts}] {msg}")
        print(f"[System] {msg}")

    def update_agent(self, agent_id: str, status: str, log_msg: str | None = None) -> None:
        if agent_id not in self.agents:
            return
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        self.agents[agent_id].status = status
        if log_msg:
            self.agents[agent_id].log.append({"ts": ts, "text": log_msg})

    def reset(self) -> None:
        self.logs = []
        for s in self.agents.values():
            s.status = "idle"
            s.log = []
            s.tokens = 0
