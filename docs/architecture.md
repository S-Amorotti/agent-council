# Architecture

## The consensus loop

```
                ┌─────────────────────────────────────┐
                │           Mission Prompt             │
                └─────────────────┬───────────────────┘
                                  │
             ┌────────────────────▼────────────────────┐
             │          PRODUCTION PHASE                │
             │  P1 ──────────────────────────┐         │
             │  (runs in parallel)            │ gather  │
             │  P2 ──────────────────────────┘         │
             └────────────────────┬────────────────────┘
                                  │
             ┌────────────────────▼────────────────────┐
             │           SANDBOX EXECUTION              │
             │  Extract ```python``` block from P1      │
             │  Run in isolated Docker container        │
             │  (skipped if noop executor)              │
             └────────────────────┬────────────────────┘
                                  │
             ┌────────────────────▼────────────────────┐
             │           VALIDATION PHASE               │
             │  V1 ──────────────────────────┐         │
             │  (runs in parallel)            │ gather  │
             │  V2 ──────────────────────────┘         │
             └────────────────────┬────────────────────┘
                                  │
                    ┌─────────────▼─────────────┐
                    │  All approved + exec OK?   │
                    └────┬──────────────────┬────┘
                       YES                  NO
                         │                  │
                   ┌─────▼──────┐   ┌───────▼────────────────┐
                   │  APPROVED  │   │  Build repair prompt    │
                   │ Save result│   │  Retry (up to max)      │
                   └────────────┘   └─────────────────────────┘
```

## Component map

| Module | File | Description |
|--------|------|-------------|
| `MissionConfig` | `src/agent_council/config.py` | Pydantic model for YAML config |
| `Orchestrator` | `src/agent_council/core/orchestrator.py` | Runs the consensus loop |
| `Agent` | `src/agent_council/core/agent.py` | Single LLM-backed agent with history |
| `LLMClient` | `src/agent_council/core/llm_client.py` | Async wrapper over OpenAI-compatible APIs |
| `MissionState` | `src/agent_council/core/state.py` | Live state for the dashboard to poll |
| `extract_blocks` | `src/agent_council/core/parsers.py` | Parse fenced code from LLM output |
| `parse_validator_json` | `src/agent_council/core/parsers.py` | Robust JSON extractor for validator output |
| `build_repair_prompt` | `src/agent_council/core/prompting.py` | Constructs feedback prompt for retry |
| `DockerExecutor` | `src/agent_council/executors/docker_exec.py` | Sandbox code runner |
| `NoopExecutor` | `src/agent_council/executors/noop.py` | No-op (research-only missions) |
| FastAPI app | `src/agent_council/server/app.py` | REST server + dashboard host |
| Dashboard | `src/agent_council/server/dashboard/index.html` | React SPA polling `/status` |
| CLI | `src/agent_council/cli.py` | `agent-council serve / examples` |

## Consensus strategies

| Value | Behaviour |
|-------|-----------|
| `unanimous` (default) | All validators must return `"approved": true` |
| `majority` | More than half must approve |

Set via `consensus:` in your config YAML.

## Adding a custom executor

Implement any class with this signature:

```python
class MyExecutor:
    def execute(self, code: str, requirements: str) -> dict:
        # returns {"success": bool, "output": str}
        ...
```

Then pass it to `Orchestrator._build_executor` by extending the factory in
`src/agent_council/core/orchestrator.py`.
