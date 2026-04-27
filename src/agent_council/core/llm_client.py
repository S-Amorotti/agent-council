from __future__ import annotations

import os
from typing import Dict, List

from openai import AsyncOpenAI

PROVIDER_CONFIG: Dict[str, Dict[str, str]] = {
    "groq": {
        "base_url": "https://api.groq.com/openai/v1",
        "env_key": "GROQ_API_KEY",
    },
    "deepinfra": {
        "base_url": "https://api.deepinfra.com/v1/openai",
        "env_key": "DEEPINFRA_API_KEY",
    },
    "fireworks": {
        "base_url": "https://api.fireworks.ai/inference/v1",
        "env_key": "FIREWORKS_API_KEY",
    },
    "huggingface": {
        "base_url": "https://api-inference.huggingface.co/models",
        "env_key": "HF_TOKEN",
    },
    "openai": {
        "base_url": "https://api.openai.com/v1",
        "env_key": "OPENAI_API_KEY",
    },
}


class LLMClient:
    """Thin async wrapper over any OpenAI-compatible API."""

    async def generate(
        self,
        provider: str,
        model: str,
        messages: List[Dict],
        temperature: float = 0.7,
    ) -> str:
        cfg = PROVIDER_CONFIG.get(provider)
        if not cfg:
            return f"[LLM ERROR] Unknown provider: {provider!r}"

        api_key = os.getenv(cfg["env_key"])
        if not api_key:
            return f"[LLM ERROR] Missing env var {cfg['env_key']}"

        client = AsyncOpenAI(base_url=cfg["base_url"], api_key=api_key)
        try:
            response = await client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            return f"[LLM ERROR] {e}"
