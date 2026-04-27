from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

load_dotenv()

# ------------------------------------------------------------------
# Config is resolved at startup from the AC_CONFIG_PATH env var set by CLI
# ------------------------------------------------------------------
_config_path = os.environ.get("AC_CONFIG_PATH")
if _config_path:
    from agent_council.config import load_config
    from agent_council.core.orchestrator import Orchestrator

    _config = load_config(_config_path)
    orchestrator = Orchestrator(_config)
else:
    orchestrator = None  # type: ignore[assignment]

# ------------------------------------------------------------------
app = FastAPI(title="Agent Council Orchestrator", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8000", "http://127.0.0.1:8000", "null"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve dashboard static files
_dashboard_dir = Path(__file__).parent / "dashboard"
app.mount("/static", StaticFiles(directory=str(_dashboard_dir)), name="static")


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(str(_dashboard_dir / "index.html"))


# ------------------------------------------------------------------
@app.get("/status")
def status():
    if orchestrator is None:
        raise HTTPException(status_code=503, detail="No config loaded.")
    return {
        **orchestrator.state.to_dict(),
        "agent_meta": orchestrator.agent_meta(),
        "mission_name": orchestrator.config.name,
    }


@app.post("/start")
def start(bg: BackgroundTasks, prompt: str | None = None):
    if orchestrator is None:
        raise HTTPException(status_code=503, detail="No config loaded.")
    if orchestrator.state.is_running:
        raise HTTPException(status_code=409, detail="Mission already running.")

    # Prefer explicit prompt param, then prompt.txt, then a sane default
    task = prompt
    if not task:
        prompt_file = Path("prompt.txt")
        if prompt_file.exists():
            task = prompt_file.read_text().strip()
    if not task:
        task = "Describe how a multi-agent consensus system works."

    bg.add_task(orchestrator.run_mission, task)
    return {"status": "started", "prompt": task}
