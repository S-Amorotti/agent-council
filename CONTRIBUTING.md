# Contributing to Agent Council

Thanks for your interest! Here's how to get started.

## Setup

```bash
git clone https://github.com/S-Amorotti/agent-council.git
cd agent-council
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env   # fill in at least one LLM key
```

## Development workflow

```bash
ruff check src/ tests/          # lint
ruff format src/ tests/         # format
mypy src/agent_council/         # type check
pytest                          # run tests
```

## Adding an example

1. Create `examples/<your-example>/config.yaml` following the schema in `docs/configuring-agents.md`.
2. Add a `README.md` in that folder explaining the use case.
3. Open a PR – no code changes needed to the core package.

## Adding a new LLM provider

1. Add the provider's base URL and env-var key name in `src/agent_council/core/llm_client.py`.
2. Add the provider string to the accepted values in `src/agent_council/config.py`.
3. Add a test fixture in `tests/unit/test_llm_client.py`.

## Pull Request Checklist

- [ ] Tests added or updated
- [ ] `ruff check` and `mypy` pass
- [ ] CHANGELOG.md entry added under `[Unreleased]`
- [ ] Docs updated if public API changed

## Code of Conduct

Please read [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) before contributing.
