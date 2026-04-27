"""Unit tests for agent_council.core.prompting."""

from agent_council.core.prompting import build_repair_prompt


def test_repair_prompt_contains_original_task():
    prompt = build_repair_prompt(
        original_task="Write a sorting algorithm",
        current_prompt="Write a sorting algorithm",
        last_primary_output="def sort(arr): ...",
        decisions=[{"approved": False, "critique": "Missing edge case for empty list"}],
        exec_output="IndexError: list index out of range",
    )
    assert "Write a sorting algorithm" in prompt
    assert "Missing edge case for empty list" in prompt
    assert "IndexError" in prompt


def test_repair_prompt_truncates_long_outputs():
    long_output = "x" * 10_000
    prompt = build_repair_prompt(
        original_task="task",
        current_prompt="prompt",
        last_primary_output=long_output,
        decisions=[],
        exec_output=long_output,
    )
    # Must not blow up and must be shorter than raw concatenation
    assert len(prompt) < len(long_output) * 2


def test_repair_prompt_handles_empty_decisions():
    prompt = build_repair_prompt(
        original_task="task",
        current_prompt="prompt",
        last_primary_output="output",
        decisions=[],
        exec_output="",
    )
    assert "ORIGINAL TASK" in prompt
