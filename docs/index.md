# Agent Council

> A general-purpose multi-agent consensus framework using a Producer/Validator architecture.

Two (or more) **Producer** agents generate a solution in parallel. Two (or more)
**Validator** agents critique it — also in parallel. If all validators approve the
solution passes. If any reject it, the feedback is distilled into a repair prompt and
the loop retries. This continues until consensus is reached or the retry cap is hit.

The framework is **domain-agnostic**: the agents, their prompts, the LLM providers,
and even the sandbox executor are all defined in a simple YAML config file.

## Quick links

- [Quickstart](quickstart.md)
- [Architecture](architecture.md)
- [Configuring agents](configuring-agents.md)
- [Writing your own example](writing-examples.md)

## Examples bundled

| Example | Description |
|---------|-------------|
| [quant-research](../examples/quant-research/) | Autonomous AI quant lab — the original MACV demo |
| [code-review](../examples/code-review/) | Two-perspective code review council |
| [research-synthesis](../examples/research-synthesis/) | Breadth/depth research synthesis, no code |
