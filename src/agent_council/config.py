from __future__ import annotations

from pathlib import Path
from typing import List

import yaml
from pydantic import BaseModel


class AgentDef(BaseModel):
    id: str
    name: str
    model: str
    provider: str
    temperature: float = 0.7
    system_prompt: str


class ExecutorConfig(BaseModel):
    type: str = "docker"
    image: str = "agent-council-sandbox"


class MissionConfig(BaseModel):
    name: str
    description: str = ""
    max_retries: int = 3
    consensus: str = "unanimous"
    executor: ExecutorConfig = ExecutorConfig()
    producers: List[AgentDef]
    validators: List[AgentDef]

    @property
    def all_agents(self) -> List[AgentDef]:
        return self.producers + self.validators


def load_config(path: str | Path) -> MissionConfig:
    raw = yaml.safe_load(Path(path).read_text())
    agents = raw.pop("agents", {})
    raw["producers"] = agents.get("producers", [])
    raw["validators"] = agents.get("validators", [])
    return MissionConfig(**raw)
