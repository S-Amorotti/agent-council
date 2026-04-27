from __future__ import annotations

from typing import Dict, List


def build_repair_prompt(
    original_task: str,
    current_prompt: str,
    last_primary_output: str,
    decisions: List[Dict],
    exec_output: str,
) -> str:
    """Construct a structured retry prompt that incorporates validator feedback."""
    critiques = "\n\n".join(
        f"- From validator {i + 1}: {d.get('critique', '').strip()}"
        for i, d in enumerate(decisions)
        if d
    )

    return (
        "You previously tried to solve the following task, but the solution was rejected.\n\n"
        "=== ORIGINAL TASK ===\n"
        f"{original_task}\n\n"
        "=== LAST SUBTASK PROMPT USED ===\n"
        f"{current_prompt}\n\n"
        "=== YOUR LAST PRIMARY OUTPUT (EXCERPT) ===\n"
        f"{last_primary_output[:4000]}\n\n"
        "=== VALIDATOR FEEDBACK ===\n"
        f"{critiques}\n\n"
        "=== EXECUTION LOG SUMMARY ===\n"
        f"{exec_output[:3000]}\n\n"
        "Your job now:\n"
        "- Keep any parts of the previous solution that are clearly correct and valuable.\n"
        "- Fix the issues highlighted by the validators and execution log.\n"
        "- If code is needed, follow the conventions strictly:\n"
        "  * Provide dependencies in a ```requirements``` block.\n"
        "  * Provide the main code in a ```python``` block.\n"
        "- If the task is research/architecture-only, focus on a clean, rigorous explanation.\n\n"
        "Now produce an improved, full solution to the ORIGINAL TASK."
    )
