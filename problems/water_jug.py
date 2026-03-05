"""
problems/water_jug.py
=====================
Milk & Water Jug Problem
Two jugs (A,B) with no measuring marks.
Goal: get exactly GOAL litres into either jug.

State   : (a, b)
Actions : fill_a  fill_b  empty_a  empty_b  pour_a→b  pour_b→a
Goal    : GOAL ∈ state
BDS     : supported
"""
from engine.problem import Problem

VARIANTS = {
    "Classic" : (4, 3, 2),
    "Medium"  : (5, 3, 4),
    "Hard"    : (8, 5, 6),
}


class WaterJugProblem(Problem):

    def __init__(self, cap_a=4, cap_b=3, goal=2):
        self.cap_a = cap_a
        self.cap_b = cap_b
        self.goal  = goal

    def initial_state(self):  return (0, 0)
    def goal_test(self, s):   return self.goal in s

    def actions(self, s):
        a, b = s
        acts = []
        if a < self.cap_a:            acts.append("fill_a")
        if b < self.cap_b:            acts.append("fill_b")
        if a > 0:                     acts.append("empty_a")
        if b > 0:                     acts.append("empty_b")
        if a > 0 and b < self.cap_b:  acts.append("pour_a→b")
        if b > 0 and a < self.cap_a:  acts.append("pour_b→a")
        return acts

    def result(self, s, action):
        a, b = s
        if action == "fill_a":   return (self.cap_a, b)
        if action == "fill_b":   return (a, self.cap_b)
        if action == "empty_a":  return (0, b)
        if action == "empty_b":  return (a, 0)
        if action == "pour_a→b":
            p = min(a, self.cap_b - b); return (a-p, b+p)
        if action == "pour_b→a":
            p = min(b, self.cap_a - a); return (a+p, b-p)
        return s

    def action_label(self, action):
        return {
            "fill_a"  : f"Fill   Jug A  (→{self.cap_a}L)",
            "fill_b"  : f"Fill   Jug B  (→{self.cap_b}L)",
            "empty_a" : "Empty  Jug A  (→0L)",
            "empty_b" : "Empty  Jug B  (→0L)",
            "pour_a→b": "Pour   A  →  B",
            "pour_b→a": "Pour   B  →  A",
        }.get(action, action)

    def supports_bds(self):       return True
    def goal_state(self):         return (self.goal, 0)
    def reverse_actions(self, s): return self.actions(s)
    def reverse_result(self, s, a): return self.result(s, a)

    def display_state(self, state):
        a, b = state
        W = self.cap_a + 2
        bar_a = "█" * a + "░" * (self.cap_a - a)
        bar_b = "█" * b + "░" * (self.cap_b - b)
        g_a = " ◄ GOAL!" if a == self.goal else ""
        g_b = " ◄ GOAL!" if b == self.goal else ""
        return (
            f"  ╔═══ Jug A ({self.cap_a}L) ════╦═══ Jug B ({self.cap_b}L) ════╗\n"
            f"  ║  [{bar_a}] {a:>2}L {g_a:<8}║  [{bar_b}] {b:>2}L {g_b:<8}║\n"
            f"  ╚══════════════════╩══════════════════╝"
        )
