from __future__ import annotations

from typing import TYPE_CHECKING, Dict, List

if TYPE_CHECKING:
    from agent_council.config import AgentDef
    from agent_council.core.llm_client import LLMClient
    from agent_council.core.state import MissionState


class Agent:
    """A single LLM-backed agent that maintains conversation history."""

    def __init__(
        self,
        definition: "AgentDef",
        llm: "LLMClient",
        state: "MissionState",
        role: str,  # "producer" | "validator"
    ) -> None:
        self.id = definition.id
        self.definition = definition
        self.llm = llm
        self.state = state
        self.role = role
        self.history: List[Dict] = [{"role": "system", "content": definition.system_prompt}]

    async def process(self, input_text: str) -> str:
        self.state.update_agent(self.id, "thinking")
        self.history.append({"role": "user", "content": input_text})

        active_status = "drafting" if self.role == "producer" else "critiquing"
        self.state.update_agent(self.id, active_status, "Processing…")

        response = await self.llm.generate(
            provider=self.definition.provider,
            model=self.definition.model,
            messages=self.history,
            temperature=self.definition.temperature,
        )

        self.state.update_agent(self.id, "done", "Response generated.")
        self.history.append({"role": "assistant", "content": response})
        return response
