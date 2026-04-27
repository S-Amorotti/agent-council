"""Unit tests for agent_council.config."""

import textwrap
from pathlib import Path

import pytest
from agent_council.config import load_config


@pytest.fixture
def minimal_config(tmp_path: Path) -> Path:
    cfg = tmp_path / "config.yaml"
    cfg.write_text(
        textwrap.dedent("""\
            name: "Test Mission"
            description: "A test"
            max_retries: 2
            consensus: unanimous
            executor:
              type: noop
              image: test-image
            agents:
              producers:
                - id: p1
                  name: "Producer One"
                  model: "llama-3.3-70b-versatile"
                  provider: groq
                  temperature: 0.3
                  system_prompt: "You are a producer."
              validators:
                - id: v1
                  name: "Validator One"
                  model: "llama-3.3-70b-versatile"
                  provider: groq
                  temperature: 0.1
                  system_prompt: 'Output JSON only: {"approved": true, "critique": ""}'
        """)
    )
    return cfg


def test_load_config_basic(minimal_config):
    cfg = load_config(minimal_config)
    assert cfg.name == "Test Mission"
    assert cfg.max_retries == 2
    assert cfg.consensus == "unanimous"
    assert len(cfg.producers) == 1
    assert len(cfg.validators) == 1
    assert cfg.producers[0].id == "p1"
    assert cfg.validators[0].id == "v1"


def test_all_agents_property(minimal_config):
    cfg = load_config(minimal_config)
    assert len(cfg.all_agents) == 2
    ids = [a.id for a in cfg.all_agents]
    assert "p1" in ids
    assert "v1" in ids


def test_executor_defaults_to_noop(minimal_config):
    cfg = load_config(minimal_config)
    assert cfg.executor.type == "noop"
