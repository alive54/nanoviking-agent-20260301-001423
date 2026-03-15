from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Callable

from .telegram_bot import TelegramUpdate, parse_update


def run_webhook_server(
    *,
    host: str,
    port: int,
    path: str,
    secret: str,
    on_message: Callable[[TelegramUpdate], None],
) -> None:
    normalized_path = path if path.startswith("/") else f"/{path}"

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self) -> None:  # noqa: N802
            if self.path != normalized_path:
                self._write(404, {"ok": False, "error": "not_found"})
                return
            if secret:
                actual = self.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
                if actual != secret:
                    self._write(403, {"ok": False, "error": "invalid_secret"})
                    return
            length = int(self.headers.get("Content-Length") or "0")
            raw = self.rfile.read(length).decode("utf-8", errors="replace")
            try:
                payload = json.loads(raw)
            except json.JSONDecodeError:
                self._write(400, {"ok": False, "error": "invalid_json"})
                return
            upd = parse_update(payload)
            if upd is not None:
                on_message(upd)
            self._write(200, {"ok": True})

        def do_GET(self) -> None:  # noqa: N802
            if self.path == "/healthz":
                self._write(200, {"ok": True})
                return
            self._write(404, {"ok": False, "error": "not_found"})

        def log_message(self, format: str, *args) -> None:  # noqa: A003
            return

        def _write(self, code: int, payload: dict) -> None:
            body = json.dumps(payload, ensure_ascii=True).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    server = ThreadingHTTPServer((host, port), Handler)
    server.serve_forever()
