from __future__ import annotations

import argparse
import json
from uuid import uuid4

from .context_store import OpenVikingContextStore
from .planner import build_plan
from .settings import load_settings
from .telegram_bot import TelegramBot, TelegramUpdate
from .telegram_webhook import run_webhook_server


def run_task(task: str) -> dict:
    store = OpenVikingContextStore()
    plan = build_plan(task)

    context_id = f"ctx-{uuid4().hex[:10]}"
    store.upsert(context_id=context_id, content=f"task={task}", tags=["task", "mvp"])

    return {
        "task": task,
        "plan": plan.steps,
        "context_saved": context_id,
        "note": "NanoViking task executed with OpenViking-aware context storage.",
    }


def _format_reply(result: dict) -> str:
    lines = [
        f"Task: {result.get('task')}",
        f"Context ID: {result.get('context_saved')}",
        "Plan:",
    ]
    for idx, step in enumerate(result.get("plan") or [], start=1):
        lines.append(f"{idx}. {step}")
    return "\n".join(lines)


def _handle_telegram_update(*, upd: TelegramUpdate, allowed_chat_id: str, bot: TelegramBot) -> None:
    if allowed_chat_id and upd.chat_id != allowed_chat_id:
        return
    result = run_task(upd.text)
    sent = bot.send_message(chat_id=upd.chat_id, text=_format_reply(result))
    print(
        json.dumps(
            {
                "chat_id": upd.chat_id,
                "update_id": upd.update_id,
                "task": upd.text,
                "sent": sent,
                "context_saved": result.get("context_saved"),
            },
            ensure_ascii=True,
        )
    )


def run_telegram_poll() -> int:
    cfg = load_settings()
    if not cfg.telegram_bot_token:
        print(json.dumps({"error": "missing_env", "name": "NANOVIKING_TELEGRAM_BOT_TOKEN"}, ensure_ascii=True))
        return 2

    bot = TelegramBot(cfg.telegram_bot_token)

    def handle(upd: TelegramUpdate) -> None:
        _handle_telegram_update(upd=upd, allowed_chat_id=cfg.telegram_allowed_chat_id, bot=bot)

    bot.loop(poll_interval_sec=cfg.telegram_poll_interval_sec, on_message=handle)
    return 0


def run_telegram_webhook() -> int:
    cfg = load_settings()
    if not cfg.telegram_bot_token:
        print(json.dumps({"error": "missing_env", "name": "NANOVIKING_TELEGRAM_BOT_TOKEN"}, ensure_ascii=True))
        return 2
    bot = TelegramBot(cfg.telegram_bot_token)

    def handle(upd: TelegramUpdate) -> None:
        _handle_telegram_update(upd=upd, allowed_chat_id=cfg.telegram_allowed_chat_id, bot=bot)

    run_webhook_server(
        host=cfg.telegram_webhook_host,
        port=cfg.telegram_webhook_port,
        path=cfg.telegram_webhook_path,
        secret=cfg.telegram_webhook_secret,
        on_message=handle,
    )
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description="NanoViking Agent MVP")
    p.add_argument("--task", default="", help="Task text")
    p.add_argument("--telegram-poll", action="store_true", help="Run Telegram long-polling bot loop")
    p.add_argument("--telegram-webhook", action="store_true", help="Run Telegram webhook server")
    args = p.parse_args()

    if args.telegram_poll:
        return run_telegram_poll()
    if args.telegram_webhook:
        return run_telegram_webhook()

    task = args.task.strip()
    if not task:
        print(json.dumps({"error": "task_required"}, ensure_ascii=True))
        return 2
    result = run_task(task)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
