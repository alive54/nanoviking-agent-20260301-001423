from __future__ import annotations

from typing import List

from .openviking_client import ContextEntry, OpenVikingClient
from .settings import load_settings


class OpenVikingContextStore:
    """Compatibility wrapper around OpenVikingClient."""

    def __init__(self) -> None:
        cfg = load_settings()
        self._client = OpenVikingClient(
            base_url=cfg.openviking_base_url,
            api_key=cfg.openviking_api_key,
            local_path=cfg.local_context_path,
        )

    def upsert(self, context_id: str, content: str, tags: List[str]) -> ContextEntry:
        return self._client.upsert(context_id=context_id, content=content, tags=tags)

    def search(self, keyword: str) -> List[ContextEntry]:
        return self._client.search(keyword)
