from __future__ import annotations

import argparse
import json
from uuid import uuid4

from .context_store import OpenVikingContextStore
from .planner import build_plan


def run_task(task: str) -> dict:
    store = OpenVikingContextStore()
    plan = build_plan(task)

    context_id = f"ctx-{uuid4().hex[:10]}"
    store.upsert(context_id=context_id, content=f"task={task}", tags=["task", "mvp"])

    return {
        "task": task,
        "plan": plan.steps,
        "context_saved": context_id,
        "note": "MVP skeleton running; integrate real nanobot/OpenViking APIs next.",
    }


def main() -> int:
    p = argparse.ArgumentParser(description="NanoViking Agent MVP")
    p.add_argument("--task", required=True, help="Task text")
    args = p.parse_args()

    result = run_task(args.task)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
