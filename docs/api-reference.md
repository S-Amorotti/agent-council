# API Reference

## REST Endpoints

The server exposes two endpoints (default: `http://127.0.0.1:8000`).

---

### `GET /status`

Returns the current mission state and agent metadata.

**Response**
```json
{
  "is_running": false,
  "logs": ["[12:00:01] Mission started", "..."],
  "agents": {
    "p1": { "status": "done", "log": [{"ts": "12:00:02", "text": "..."}], "tokens": 0 },
    "v1": { "status": "idle", "log": [], "tokens": 0 }
  },
  "agent_meta": {
    "p1": { "name": "Research Architect", "model": "llama-3.3-70b-versatile", "role": "producer", "provider": "groq" },
    "v1": { "name": "Validator", "model": "llama-3.3-70b-versatile", "role": "validator", "provider": "groq" }
  },
  "mission_name": "Quant Research Lab"
}
```

---

### `POST /start`

Starts a mission in the background.

**Query parameters**

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `prompt` | string | (from `prompt.txt` or built-in default) | The task to run |

**Example**
```bash
curl -X POST "http://127.0.0.1:8000/start?prompt=Write+a+bubble+sort"
```

**Response**
```json
{ "status": "started", "prompt": "Write a bubble sort" }
```

Returns `409` if a mission is already running.
Returns `503` if no config was loaded.

---

## Python SDK

You can also use the orchestrator programmatically:

```python
import asyncio
from dotenv import load_dotenv
from agent_council.config import load_config
from agent_council.core.orchestrator import Orchestrator

load_dotenv()

async def main():
    config = load_config("examples/research-synthesis/config.yaml")
    orch = Orchestrator(config)
    await orch.run_mission("Explain attention mechanisms in transformers.")
    print(orch.state.logs)

asyncio.run(main())
```
