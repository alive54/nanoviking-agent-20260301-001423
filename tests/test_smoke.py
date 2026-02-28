import unittest

from nanoviking_agent.main import run_task


class SmokeTest(unittest.TestCase):
    def test_run_task_smoke(self) -> None:
        out = run_task("hello")
        self.assertEqual(out["task"], "hello")
        self.assertTrue(out["context_saved"].startswith("ctx-"))
        self.assertGreaterEqual(len(out["plan"]), 3)


if __name__ == "__main__":
    unittest.main()
