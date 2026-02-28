from nanoviking_agent.main import run_task


def test_run_task_smoke():
    out = run_task("hello")
    assert out["task"] == "hello"
    assert out["context_saved"].startswith("ctx-")
    assert len(out["plan"]) >= 3
