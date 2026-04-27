# Configuring Agents

Every aspect of a mission is defined in a YAML file. Pass it to the CLI:

```bash
agent-council serve --config my-mission/config.yaml
```

## Full schema

```yaml
name: "My Mission"                # displayed in the dashboard header
description: "What this does"     # shown in `agent-council examples`
max_retries: 3                    # max producer→validate rounds
consensus: unanimous              # unanimous | majority

executor:
  type: docker                    # docker | noop
  image: my-sandbox-image         # Docker image name (used when type=docker)

agents:
  producers:                      # 1 or more
    - id: p1                      # unique ID – used in state/logs
      name: "My Producer"         # shown in dashboard agent card
      model: "llama-3.3-70b-versatile"
      provider: groq              # groq | deepinfra | fireworks | huggingface | openai
      temperature: 0.3
      system_prompt: |
        You are a helpful producer agent.
        ...

  validators:                     # 1 or more
    - id: v1
      name: "My Validator"
      model: "llama-3.3-70b-versatile"
      provider: groq
      temperature: 0.1
      system_prompt: |
        Output STRICT JSON ONLY:
        {"approved": <true|false>, "critique": "..."}
```

## Supported providers

| `provider` value | Env var needed | Notes |
|------------------|----------------|-------|
| `groq` | `GROQ_API_KEY` | Free tier; fast inference |
| `deepinfra` | `DEEPINFRA_API_KEY` | Many open models |
| `fireworks` | `FIREWORKS_API_KEY` | Fast, cheap |
| `huggingface` | `HF_TOKEN` | Inference API |
| `openai` | `OPENAI_API_KEY` | GPT-4o, etc. |

## Tips

**Validator system prompts must end with a JSON instruction.** The orchestrator
calls `parse_validator_json()` on every validator response. Any prose before or
after the `{...}` block is ignored, but the JSON key `approved` must be present.

**Producer system prompts should specify when to output code blocks.** The
orchestrator calls `extract_blocks()` on the *first* producer's output to decide
whether to run the sandbox. Use ` ```python ``` ` and ` ```requirements ``` ` fences.

**Use `noop` executor for research-only missions** — no Docker required, faster
iteration, no sandbox build step.
