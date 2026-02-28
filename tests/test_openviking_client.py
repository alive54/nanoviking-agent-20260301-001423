import tempfile
import unittest
from pathlib import Path

from nanoviking_agent.openviking_client import OpenVikingClient


class OpenVikingClientTest(unittest.TestCase):
    def test_local_fallback_upsert_and_search(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "context.jsonl"
            client = OpenVikingClient(base_url="", api_key="", local_path=p)
            client.upsert("ctx-1", "telegram flow plan", ["telegram", "plan"])
            hits = client.search("telegram")
            self.assertEqual(len(hits), 1)
            self.assertEqual(hits[0].context_id, "ctx-1")


if __name__ == "__main__":
    unittest.main()
