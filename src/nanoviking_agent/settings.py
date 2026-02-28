from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class AgentSettings:
    telegram_bot_token: str
    telegram_allowed_chat_id: str
    telegram_poll_interval_sec: int
    openviking_base_url: str
    openviking_api_key: str
    local_context_path: Path


def _int_env(name: str, default: int) -> int:
    raw = (os.getenv(name) or "").strip()
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError:
        return default


def load_settings() -> AgentSettings:
    return AgentSettings(
        telegram_bot_token=(os.getenv("NANOVIKING_TELEGRAM_BOT_TOKEN") or "").strip(),
        telegram_allowed_chat_id=(os.getenv("NANOVIKING_TELEGRAM_CHAT_ID") or "").strip(),
        telegram_poll_interval_sec=max(1, _int_env("NANOVIKING_TELEGRAM_POLL_INTERVAL_SEC", 3)),
        openviking_base_url=(os.getenv("NANOVIKING_OPENVIKING_BASE_URL") or "").strip(),
        openviking_api_key=(os.getenv("NANOVIKING_OPENVIKING_API_KEY") or "").strip(),
        local_context_path=Path(os.getenv("NANOVIKING_LOCAL_CONTEXT_PATH") or ".nanoviking/context.jsonl").resolve(),
    )
