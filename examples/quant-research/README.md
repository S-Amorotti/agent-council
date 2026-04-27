# Quant Research Lab

The flagship example — the original MACV demo. Two producer agents write and refine
a quantitative trading strategy, two validator agents critique it, and the code runs
in an isolated Docker sandbox before final approval.

## What it does

1. **P1 (Research Architect)** — designs the strategy: algorithm, data sources, risk rules.
2. **P2 (Python Specialist)** — refines the code: clean functions, type hints, edge-case handling.
3. **V1 (Execution Validator)** — checks the sandbox output: import errors, runtime crashes, wrong outputs.
4. **V2 (Code Reviewer)** — reviews theory and code quality: math correctness, style, maintainability.

The loop repeats up to 3 times until both validators approve.

## Prerequisites

- Docker Desktop running
- A `GROQ_API_KEY` in your `.env`

## Running

```bash
# Build the sandbox image (first time only)
docker compose build sandbox-builder

# Start the server
agent-council serve --config examples/quant-research/config.yaml

# Open the dashboard
open http://127.0.0.1:8000
```

Or with Docker Compose:

```bash
docker compose up --build
open index.html          # open dashboard/index.html from project root
```

## Outputs

- `mission_log.txt` — full agent conversation and execution logs
- `final_result.txt` — final approved (or best draft) strategy code
