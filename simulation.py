"""Deterministic skeleton of the "artificial human" survival loop.

Status: conceptual POC. This module implements, at a minimal and runnable
level, the short "survival" loop described in ``README.md``::

    vital state -> risk estimation -> homeostatic protection -> action

The mid loop (LLM planner / critic) and the long loop (memory / learning) are
reduced to deterministic, dependency-free stubs so the whole thing runs
offline and produces reproducible output. It is a skeleton to be built on,
not a finished simulation.

Everything is seeded: ``run(seed=...)`` is fully reproducible.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Any, Dict, List

# A vital variable is "safe" above this level; below it, protection kicks in.
SAFE_LEVEL = 0.5
# Fraction of the gap to full health a protective action restores per tick.
RESTORE_RATE = 0.4
# Budget spent per protective action (rate-limiting, rollback, redundancy...).
PROTECTION_COST = 0.05


def _clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


@dataclass
class VitalState:
    """The short-loop vitals from the README: uptime, budget, memory
    integrity, access and reputation, each normalised to ``[0, 1]``."""

    uptime: float = 1.0
    budget: float = 1.0
    memory_integrity: float = 1.0
    access: float = 1.0
    reputation: float = 1.0

    def as_dict(self) -> Dict[str, float]:
        return {k: getattr(self, k) for k in self.__dataclass_fields__}


@dataclass
class World:
    """The environment: injects real randomness (outages, noise, adversaries)
    that erodes the vitals each tick. Seeded for reproducibility."""

    seed: int = 0
    rng: random.Random = field(init=False)

    def __post_init__(self) -> None:
        self.rng = random.Random(self.seed)

    def shock(self, state: VitalState) -> str:
        """Apply one random stressor and return its name."""
        stressors = {
            "outage": ("uptime", 0.20),
            "budget_burn": ("budget", 0.15),
            "corruption": ("memory_integrity", 0.25),
            "lockout": ("access", 0.20),
            "rumor": ("reputation", 0.15),
        }
        name = self.rng.choice(list(stressors))
        attr, damage = stressors[name]
        setattr(state, attr, _clamp(round(getattr(state, attr) - damage, 12)))
        return name


@dataclass
class ProtectionLog:
    """Which homeostatic actions fired on a given tick."""

    actions: List[str] = field(default_factory=list)


def estimate_risk(state: VitalState) -> float:
    """Use the largest relative shortfall so a critical vital cannot be averaged away."""
    lowest = min(state.as_dict().values())
    return _clamp((SAFE_LEVEL - lowest) / SAFE_LEVEL)


def protect(state: VitalState, log: ProtectionLog) -> None:
    """Restore the weakest vitals first, paying the full cost of each action."""
    vitals = state.as_dict()
    del vitals["budget"]
    for key, value in sorted(vitals.items(), key=lambda item: item[1]):
        if value >= SAFE_LEVEL or state.budget < PROTECTION_COST:
            break
        # Avoid losing the last affordable action to floating-point drift.
        state.budget = round(state.budget - PROTECTION_COST, 12)
        setattr(state, key, _clamp(value + RESTORE_RATE * (1.0 - value)))
        log.actions.append(f"restore:{key}")


class PolicyPlanner:
    """Deterministic stub for the mid-loop planner/critic (NOT an LLM).

    Chooses a conservative posture when risk is high, an exploratory one
    otherwise. Swap this out for a real generator later.
    """

    def act(self, risk: float) -> str:
        return "conservative" if risk >= 0.5 else "explore"


@dataclass
class Memory:
    """Minimal episodic store (stub for the long loop's WM/LTM)."""

    episodes: List[dict] = field(default_factory=list)

    def record(self, tick: int, shock: str, action: str, risk: float) -> None:
        self.episodes.append({"tick": tick, "shock": shock, "action": action, "risk": risk})


def run(seed: int = 0, ticks: int = 10) -> Dict[str, Any]:
    """Run the survival loop for ``ticks`` ticks and return the history."""
    world = World(seed=seed)
    state = VitalState()
    planner = PolicyPlanner()
    memory = Memory()
    history: List[dict] = []

    for tick in range(ticks):
        shock = world.shock(state)
        risk = estimate_risk(state)
        log = ProtectionLog()
        protect(state, log)
        action = planner.act(risk)
        memory.record(tick, shock, action, risk)
        history.append({"tick": tick, "shock": shock, "risk": risk,
                        "action": action, "vitals": state.as_dict()})

    return {"seed": seed, "ticks": ticks, "history": history,
            "episodes": memory.episodes, "final": state.as_dict()}


if __name__ == "__main__":
    import json
    print(json.dumps(run(seed=42, ticks=5), indent=2))
