from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class AgentSettings:
    telegram_bot_token: str
    telegram_allowed_chat_id: str
    telegram_poll_interval_sec: int
    telegram_webhook_host: str
    telegram_webhook_port: int
    telegram_webhook_path: str
    telegram_webhook_secret: str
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
        telegram_webhook_host=(os.getenv("NANOVIKING_TELEGRAM_WEBHOOK_HOST") or "0.0.0.0").strip(),
        telegram_webhook_port=max(1, _int_env("NANOVIKING_TELEGRAM_WEBHOOK_PORT", 8080)),
        telegram_webhook_path=(os.getenv("NANOVIKING_TELEGRAM_WEBHOOK_PATH") or "/telegram/webhook").strip(),
        telegram_webhook_secret=(os.getenv("NANOVIKING_TELEGRAM_WEBHOOK_SECRET") or "").strip(),
        openviking_base_url=(os.getenv("NANOVIKING_OPENVIKING_BASE_URL") or "").strip(),
        openviking_api_key=(os.getenv("NANOVIKING_OPENVIKING_API_KEY") or "").strip(),
        local_context_path=Path(os.getenv("NANOVIKING_LOCAL_CONTEXT_PATH") or ".nanoviking/context.jsonl").resolve(),
    )
