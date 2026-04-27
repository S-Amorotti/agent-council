from __future__ import annotations

import asyncio
import datetime
from pathlib import Path
from typing import TYPE_CHECKING, Dict, List, Optional

from agent_council.core.agent import Agent
from agent_council.core.llm_client import LLMClient
from agent_council.core.parsers import extract_blocks, parse_validator_json
from agent_council.core.prompting import build_repair_prompt
from agent_council.core.state import MissionState

if TYPE_CHECKING:
    from agent_council.config import MissionConfig
    from agent_council.executors.base import Executor


class Orchestrator:
    """
    Runs the Producer → Execute → Validate → Repair loop until consensus is
    reached or max_retries is exhausted.
    """

    def __init__(self, config: "MissionConfig") -> None:
        self.config = config
        self.llm = LLMClient()
        self.state = MissionState([a.id for a in config.all_agents])
        self.executor: "Executor" = self._build_executor()

        self.producers: List[Agent] = [
            Agent(a, self.llm, self.state, "producer") for a in config.producers
        ]
        self.validators: List[Agent] = [
            Agent(a, self.llm, self.state, "validator") for a in config.validators
        ]

        self._log_file = Path("mission_log.txt")
        self._final_file = Path("final_result.txt")

    # ------------------------------------------------------------------
    def _build_executor(self) -> "Executor":
        cfg = self.config.executor
        if cfg.type == "docker":
            from agent_council.executors.docker_exec import DockerExecutor

            return DockerExecutor(image=cfg.image)
        from agent_council.executors.noop import NoopExecutor

        return NoopExecutor()

    def _consensus_reached(self, decisions: List[Dict]) -> bool:
        if self.config.consensus == "majority":
            approved = sum(1 for d in decisions if d.get("approved"))
            return approved > len(decisions) / 2
        return all(d.get("approved") for d in decisions)

    # ------------------------------------------------------------------
    def _write_log(self, section: str, content: str) -> None:
        ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self._log_file.open("a", encoding="utf-8") as f:
            f.write(f"\n{'=' * 20} {section} [{ts}] {'=' * 20}\n{content}\n")

    def _save_final(self, content: str, status: str) -> None:
        with self._final_file.open("w", encoding="utf-8") as f:
            f.write(f"=== AGENT COUNCIL RESULT: {status} ===\n")
            f.write(f"Date: {datetime.datetime.now()}\n\n")
            f.write(content)

    # ------------------------------------------------------------------
    async def run_mission(self, prompt: str) -> None:
        self.state.reset()
        self._log_file.write_text(f"MISSION START: {prompt}\n")
        self.state.is_running = True
        self.state.log_system(f"Mission started — {self.config.name}")

        original_task = prompt
        current_prompt = prompt
        approved = False
        attempt = 0
        best_output = ""
        last_output = ""

        try:
            while not approved and attempt < self.config.max_retries:
                attempt += 1
                self.state.log_system(f"Round {attempt} — Production phase")

                # --- 1. Producers run in parallel ---
                producer_outputs: List[str] = await asyncio.gather(
                    *[p.process(f"Task:\n{current_prompt}") for p in self.producers]
                )
                last_output = producer_outputs[0]
                self._write_log(
                    f"ROUND {attempt} PRODUCERS",
                    "\n\n".join(
                        f"{p.definition.name}:\n{out}"
                        for p, out in zip(self.producers, producer_outputs)
                    ),
                )

                # --- 2. Execute ---
                exec_result = await self._run_executor(producer_outputs[0])
                exec_log = f"Output:\n{exec_result['output']}"
                self._write_log(f"ROUND {attempt} EXECUTION", exec_log)

                if exec_result["success"]:
                    best_output = last_output

                # --- 3. Validators run in parallel ---
                self.state.log_system("Validation phase")
                val_input = self._build_validator_input(
                    original_task, current_prompt, producer_outputs, exec_result
                )
                validator_outputs: List[str] = await asyncio.gather(
                    *[v.process(val_input) for v in self.validators]
                )
                decisions = [parse_validator_json(o) for o in validator_outputs]
                self._write_log(
                    f"ROUND {attempt} VALIDATION",
                    "\n\n".join(
                        f"{v.definition.name}:\n{o}"
                        for v, o in zip(self.validators, validator_outputs)
                    ),
                )

                # --- 4. Consensus check ---
                exec_ok = bool(exec_result["success"])
                if self._consensus_reached(decisions) and exec_ok:
                    approved = True
                    self.state.log_system("Consensus reached — mission complete.")
                    self._save_final(last_output, "APPROVED")
                else:
                    self.state.log_system(
                        "Rejected — building repair prompt and retrying…"
                    )
                    current_prompt = build_repair_prompt(
                        original_task=original_task,
                        current_prompt=current_prompt,
                        last_primary_output=last_output,
                        decisions=decisions,
                        exec_output=str(exec_result["output"]),
                    )

            if not approved:
                self.state.log_system("Max retries reached — saving best draft.")
                self._save_final(best_output, "CONSENSUS FAILED (DRAFT)")

        except Exception as e:
            self.state.log_system(f"Error: {e}")
            raise
        finally:
            self.state.is_running = False

    # ------------------------------------------------------------------
    async def _run_executor(self, primary_output: str) -> Dict:
        code, reqs, has_code = extract_blocks(primary_output)

        if not has_code:
            self.state.log_system("No ```python``` block detected — skipping sandbox.")
            return {
                "success": True,
                "output": "Execution skipped: no explicit code block in primary output.",
            }

        self.state.log_system("Code block detected — running sandbox…")
        loop = asyncio.get_running_loop()
        result = await loop.run_in_executor(None, self.executor.execute, code, reqs)
        self.state.log_system(
            f"Sandbox: {'success' if result['success'] else 'failed'}"
        )
        return result

    @staticmethod
    def _build_validator_input(
        original_task: str,
        current_prompt: str,
        producer_outputs: List[str],
        exec_result: Dict,
    ) -> str:
        sections = [
            "=== TASK DESCRIPTION ===",
            original_task,
            "=== CURRENT SUBTASK PROMPT ===",
            current_prompt,
        ]
        for i, out in enumerate(producer_outputs, 1):
            sections += [f"=== PRODUCER {i} OUTPUT ===", out]
        sections += [
            "=== EXECUTION RESULT ===",
            f"success: {exec_result['success']}",
            f"log:\n{exec_result['output']}",
            'Return STRICT JSON only: {"approved": bool, "critique": "..."}',
        ]
        return "\n\n".join(sections)

    # ------------------------------------------------------------------
    def agent_meta(self) -> Dict:
        meta = {}
        for a in self.producers + self.validators:
            meta[a.id] = {
                "name": a.definition.name,
                "model": a.definition.model,
                "role": "producer" if a in self.producers else "validator",
                "provider": a.definition.provider,
            }
        return meta
