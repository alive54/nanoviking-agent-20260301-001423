from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import List


@dataclass
class ContextEntry:
    context_id: str
    content: str
    tags: List[str]


class OpenVikingClient:
    """Best-effort OpenViking client with local JSONL fallback."""

    def __init__(self, *, base_url: str, api_key: str, local_path: Path):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.local_path = local_path

    def upsert(self, context_id: str, content: str, tags: List[str]) -> ContextEntry:
        entry = ContextEntry(context_id=context_id, content=content, tags=tags)
        if self.base_url:
            ok = self._upsert_remote(entry)
            if ok:
                return entry
        self._append_local(entry)
        return entry

    def search(self, keyword: str) -> List[ContextEntry]:
        if self.base_url:
            remote = self._search_remote(keyword)
            if remote is not None:
                return remote
        return self._search_local(keyword)

    def _headers(self) -> dict:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def _upsert_remote(self, entry: ContextEntry) -> bool:
        payload = {
            "id": entry.context_id,
            "content": entry.content,
            "tags": entry.tags,
        }
        req = urllib.request.Request(
            f"{self.base_url}/api/v1/context/upsert",
            data=json.dumps(payload, ensure_ascii=True).encode("utf-8"),
            method="POST",
            headers=self._headers(),
        )
        try:
            with urllib.request.urlopen(req, timeout=8) as resp:
                return 200 <= int(resp.status) < 300
        except (urllib.error.URLError, TimeoutError, ValueError):
            return False

    def _search_remote(self, keyword: str) -> List[ContextEntry] | None:
        req = urllib.request.Request(
            f"{self.base_url}/api/v1/context/search?q={urllib.parse.quote(keyword)}",
            method="GET",
            headers=self._headers(),
        )
        try:
            with urllib.request.urlopen(req, timeout=8) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
        except (urllib.error.URLError, TimeoutError, ValueError):
            return None

        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            return None
        rows = parsed.get("items") if isinstance(parsed, dict) else None
        if not isinstance(rows, list):
            return None
        out: List[ContextEntry] = []
        for item in rows:
            if not isinstance(item, dict):
                continue
            context_id = str(item.get("id") or item.get("context_id") or "").strip()
            content = str(item.get("content") or "").strip()
            tags_raw = item.get("tags")
            tags = [str(t) for t in tags_raw] if isinstance(tags_raw, list) else []
            if context_id:
                out.append(ContextEntry(context_id=context_id, content=content, tags=tags))
        return out

    def _append_local(self, entry: ContextEntry) -> None:
        self.local_path.parent.mkdir(parents=True, exist_ok=True)
        row = {
            "id": entry.context_id,
            "content": entry.content,
            "tags": entry.tags,
        }
        with self.local_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=True) + "\n")

    def _search_local(self, keyword: str) -> List[ContextEntry]:
        if not self.local_path.exists():
            return []
        key = keyword.lower().strip()
        out: List[ContextEntry] = []
        for line in self.local_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            context_id = str(row.get("id") or "").strip()
            content = str(row.get("content") or "").strip()
            tags_raw = row.get("tags")
            tags = [str(t) for t in tags_raw] if isinstance(tags_raw, list) else []
            if not context_id:
                continue
            full = f"{content} {' '.join(tags)}".lower()
            if key in full:
                out.append(ContextEntry(context_id=context_id, content=content, tags=tags))
        return out
