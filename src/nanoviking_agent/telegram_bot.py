from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Dict, List


@dataclass
class TelegramUpdate:
    update_id: int
    chat_id: str
    text: str


class TelegramBot:
    def __init__(self, token: str):
        if not token.strip():
            raise ValueError("telegram token is required")
        self.token = token.strip()
        self.base = f"https://api.telegram.org/bot{self.token}"

    def get_updates(self, *, offset: int, timeout_sec: int = 20) -> List[TelegramUpdate]:
        url = f"{self.base}/getUpdates?offset={offset}&timeout={timeout_sec}"
        parsed = self._request_json(url, method="GET", payload=None)
        if not isinstance(parsed, dict) or not bool(parsed.get("ok")):
            return []
        result = parsed.get("result")
        if not isinstance(result, list):
            return []
        updates: List[TelegramUpdate] = []
        for item in result:
            upd = parse_update(item)
            if upd is not None:
                updates.append(upd)
        return updates

    def send_message(self, *, chat_id: str, text: str) -> bool:
        payload = {"chat_id": chat_id, "text": text[:3500]}
        parsed = self._request_json(
            f"{self.base}/sendMessage",
            method="POST",
            payload=payload,
        )
        return isinstance(parsed, dict) and bool(parsed.get("ok"))

    def loop(
        self,
        *,
        poll_interval_sec: int,
        on_message,
    ) -> None:
        offset = 0
        while True:
            updates = self.get_updates(offset=offset, timeout_sec=20)
            for upd in updates:
                offset = max(offset, upd.update_id + 1)
                on_message(upd)
            time.sleep(max(1, poll_interval_sec))

    def _request_json(self, url: str, *, method: str, payload: Dict | None) -> Dict | None:
        data = None
        headers = {"Content-Type": "application/json"}
        if payload is not None:
            data = json.dumps(payload, ensure_ascii=True).encode("utf-8")
        req = urllib.request.Request(url, data=data, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
        except (urllib.error.URLError, TimeoutError, ValueError):
            return None
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return None


def parse_update(item: Dict) -> TelegramUpdate | None:
    if not isinstance(item, dict):
        return None
    update_id = int(item.get("update_id") or 0)
    msg = item.get("message")
    if not isinstance(msg, dict):
        return None
    chat = msg.get("chat")
    if not isinstance(chat, dict):
        return None
    chat_id = str(chat.get("id") or "")
    text = str(msg.get("text") or "").strip()
    if update_id <= 0 or not chat_id or not text:
        return None
    return TelegramUpdate(update_id=update_id, chat_id=chat_id, text=text)
