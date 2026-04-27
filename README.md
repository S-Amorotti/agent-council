# Agent Council

**A general-purpose multi-agent consensus framework — Producer / Validator architecture.**

Agents that critique each other produce better outputs than a single agent alone.
Agent Council formalises that loop: **Producer** agents draft a solution in parallel,
**Validator** agents critique it in parallel, and the cycle repeats until consensus
is reached or the retry cap is hit.

Everything — agents, prompts, LLM providers, sandbox — is defined in a single YAML
config file. No code changes needed to run a new use case.

---

## How it works

```
Prompt ──► Producers (parallel) ──► Sandbox ──► Validators (parallel)
                ▲                                       │
                └───── Repair prompt ◄── Rejected ──────┘
                                                        │
                                               Approved ──► Result
```

1. **Producers** generate the solution (code, research, analysis…).
2. **Sandbox** executes any detected `python` code block in an isolated Docker container.
3. **Validators** each return `{"approved": true/false, "critique": "..."}`.
4. If all validators approve and execution succeeded → **done**.
5. Otherwise, validator critiques are merged into a repair prompt and the loop retries.

---

## Quickstart

### With Docker (recommended)

```bash
git clone https://github.com/S-Amorotti/agent-council.git
cd agent-council
cp .env.example .env        # add at minimum GROQ_API_KEY=gsk_...
docker compose up --build
```

Open **http://localhost:8000**, type a prompt, click **Run Mission**.

### With pip

```bash
pip install agent-council
cp .env.example .env
agent-council serve --config examples/quant-research/config.yaml
```

---

## Examples

| Example | Use case | Executor |
|---------|----------|----------|
| [`quant-research`](examples/quant-research/) | AI quant strategy (original demo) | Docker sandbox |
| [`code-review`](examples/code-review/) | Refactoring + security council | None (research) |
| [`research-synthesis`](examples/research-synthesis/) | Breadth/depth academic synthesis | None (research) |

```bash
agent-council examples          # list all
agent-council serve --config examples/code-review/config.yaml
```

---

## Configuration

A complete mission is defined in one YAML file:

```yaml
name: "My Mission"
max_retries: 3
consensus: unanimous       # unanimous | majority

executor:
  type: docker             # docker | noop
  image: my-sandbox-image

agents:
  producers:
    - id: p1
      name: "Drafter"
      model: "llama-3.3-70b-versatile"
      provider: groq        # groq | deepinfra | fireworks | huggingface | openai
      temperature: 0.3
      system_prompt: |
        You are a helpful drafter. When writing code, use ```python``` blocks.

  validators:
    - id: v1
      name: "Reviewer"
      model: "llama-3.3-70b-versatile"
      provider: groq
      temperature: 0.1
      system_prompt: |
        Output STRICT JSON only: {"approved": bool, "critique": "..."}
```

See [docs/configuring-agents.md](docs/configuring-agents.md) for the full schema.

---

## Requirements

- Python 3.10+
- Docker Desktop (only for examples that use the sandbox executor)
- At least one LLM provider API key (Groq has a generous free tier)

---

## Development

```bash
git clone https://github.com/S-Amorotti/agent-council.git
cd agent-council
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env

ruff check src/ tests/
pytest
```

---

## Project structure

```
src/agent_council/
├── core/
│   ├── agent.py          # Agent with conversation history
│   ├── orchestrator.py   # Main consensus loop
│   ├── llm_client.py     # Provider-agnostic async LLM wrapper
│   ├── state.py          # Live mission state (polled by dashboard)
│   ├── parsers.py        # Code block + JSON extraction helpers
│   └── prompting.py      # Repair prompt builder
├── executors/
│   ├── docker_exec.py    # Docker sandbox
│   └── noop.py           # No-op (research mode)
├── server/
│   ├── app.py            # FastAPI server
│   └── dashboard/        # React dashboard (single HTML file)
├── config.py             # YAML config loader (Pydantic)
└── cli.py                # `agent-council` CLI
examples/
├── quant-research/       # Original MACV demo
├── code-review/
└── research-synthesis/
```

---

## Contributing

Pull requests welcome! See [CONTRIBUTING.md](CONTRIBUTING.md).

For new use cases, just add a folder under `examples/` — no core changes needed.

---

## License

[MIT](LICENSE) © 2025 Sean Amorotti
