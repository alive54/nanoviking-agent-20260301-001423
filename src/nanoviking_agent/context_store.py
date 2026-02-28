from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List


@dataclass
class ContextEntry:
    context_id: str
    content: str
    tags: List[str]


class OpenVikingContextStore:
    """MVP wrapper. Replace with real OpenViking SDK calls."""

    def __init__(self) -> None:
        self._mem: Dict[str, ContextEntry] = {}

    def upsert(self, context_id: str, content: str, tags: List[str]) -> ContextEntry:
        entry = ContextEntry(context_id=context_id, content=content, tags=tags)
        self._mem[context_id] = entry
        return entry

    def search(self, keyword: str) -> List[ContextEntry]:
        key = keyword.lower().strip()
        return [e for e in self._mem.values() if key in e.content.lower() or any(key in t.lower() for t in e.tags)]
