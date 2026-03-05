"""
engine/problem.py
Abstract base class for all search problems.
"""
from abc import ABC, abstractmethod
from typing import Any, List


class Problem(ABC):

    @abstractmethod
    def initial_state(self) -> Any: ...

    @abstractmethod
    def goal_test(self, state: Any) -> bool: ...

    @abstractmethod
    def actions(self, state: Any) -> List[Any]: ...

    @abstractmethod
    def result(self, state: Any, action: Any) -> Any: ...

    def step_cost(self, state: Any, action: Any) -> float:
        return 1.0

    def action_label(self, action: Any) -> str:
        return str(action)

    # ── Optional BDS support ──────────────────────────────────────────────────
    def supports_bds(self) -> bool:
        return False

    def goal_state(self) -> Any:
        raise NotImplementedError

    def reverse_actions(self, state: Any) -> List[Any]:
        raise NotImplementedError

    def reverse_result(self, state: Any, action: Any) -> Any:
        raise NotImplementedError

    # ── Optional rich display ─────────────────────────────────────────────────
    def display_state(self, state: Any) -> str:
        return str(state)
