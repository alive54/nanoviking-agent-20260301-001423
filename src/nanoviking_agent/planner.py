from __future__ import annotations

from dataclasses import dataclass
from typing import List


@dataclass
class Plan:
    goal: str
    steps: List[str]


def build_plan(goal: str) -> Plan:
    g = goal.strip()
    return Plan(
        goal=g,
        steps=[
            "Load relevant long-term context from OpenViking",
            "Select tool workflow and generate action plan",
            "Execute actions and capture outputs",
            "Write back distilled memory to OpenViking",
            "Return final response with context trace",
        ],
    )
