"""
Integration test: full mission loop with a fake LLM and noop executor.

The fake LLM always approves on the first round so we verify the happy path
end-to-end without hitting any real API.
"""

from __future__ import annotations

import textwrap
from pathlib import Path
from typing import Dict, List
from unittest.mock import AsyncMock, patch

import pytest
from agent_council.config import load_config
from agent_council.core.orchestrator import Orchestrator


@pytest.fixture
def mission_config(tmp_path: Path):
    cfg = tmp_path / "config.yaml"
    cfg.write_text(
        textwrap.dedent("""\
            name: "Integration Test"
            max_retries: 3
            consensus: unanimous
            executor:
              type: noop
            agents:
              producers:
                - id: p1
                  name: "Producer"
                  model: "test-model"
                  provider: groq
                  temperature: 0.3
                  system_prompt: "You are a producer."
              validators:
                - id: v1
                  name: "Validator"
                  model: "test-model"
                  provider: groq
                  temperature: 0.1
                  system_prompt: "Output JSON only."
        """)
    )
    return load_config(cfg)


@pytest.fixture(autouse=True)
def no_log_files(tmp_path, monkeypatch):
    """Redirect log file writes to tmp_path."""
    monkeypatch.chdir(tmp_path)


async def fake_generate_approved(provider, model, messages, temperature=0.7) -> str:
    last_role = messages[-1]["role"] if messages else "user"
    # If it's a validator call (system prompt contains "JSON"), return approval
    system = messages[0]["content"] if messages else ""
    if "JSON" in system or "approved" in system.lower():
        return '{"approved": true, "critique": "Looks good"}'
    return "Here is my solution: a well thought-out answer."


@pytest.mark.asyncio
async def test_mission_reaches_consensus(mission_config):
    orchestrator = Orchestrator(mission_config)

    with patch.object(
        orchestrator.llm, "generate", side_effect=fake_generate_approved
    ):
        await orchestrator.run_mission("Write a hello world program.")

    assert not orchestrator.state.is_running
    assert any("Consensus reached" in log for log in orchestrator.state.logs)


@pytest.mark.asyncio
async def test_mission_saves_final_file(mission_config, tmp_path):
    orchestrator = Orchestrator(mission_config)

    with patch.object(
        orchestrator.llm, "generate", side_effect=fake_generate_approved
    ):
        await orchestrator.run_mission("Simple task.")

    final = tmp_path / "final_result.txt"
    assert final.exists()
    assert "APPROVED" in final.read_text()


async def fake_generate_rejected(provider, model, messages, temperature=0.7) -> str:
    system = messages[0]["content"] if messages else ""
    if "JSON" in system or "approved" in system.lower():
        return '{"approved": false, "critique": "Not good enough"}'
    return "A mediocre solution."


@pytest.mark.asyncio
async def test_mission_exhausts_retries(mission_config):
    orchestrator = Orchestrator(mission_config)

    with patch.object(
        orchestrator.llm, "generate", side_effect=fake_generate_rejected
    ):
        await orchestrator.run_mission("An impossible task.")

    assert not orchestrator.state.is_running
    assert any("Max retries" in log for log in orchestrator.state.logs)
