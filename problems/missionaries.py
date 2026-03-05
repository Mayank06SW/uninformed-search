"""
problems/missionaries.py
=========================
Missionaries & Cannibals
3M + 3C cross a river.  Boat: 1–2 people.
Cannibals must never outnumber missionaries on either bank.

State   : (m_left, c_left, boat)   boat ∈ {'L','R'}
Initial : (3, 3, 'L')
Goal    : (0, 0, 'R')
BDS     : supported
"""
from engine.problem import Problem

M = C = 3
_LOADS = [(1,0),(0,1),(1,1),(2,0),(0,2)]


class MissionariesProblem(Problem):

    def initial_state(self): return (M, C, 'L')
    def goal_test(self, s):  return s == (0, 0, 'R')

    def _safe(self, ml, cl):
        mr, cr = M-ml, C-cl
        if ml>0 and cl>ml: return False
        if mr>0 and cr>mr: return False
        return True

    def actions(self, s):
        ml, cl, boat = s
        out = []
        for dm, dc in _LOADS:
            nm = ml-dm if boat=='L' else ml+dm
            nc = cl-dc if boat=='L' else cl+dc
            if 0<=nm<=M and 0<=nc<=C and self._safe(nm, nc):
                out.append((dm, dc))
        return out

    def result(self, s, action):
        ml, cl, boat = s
        dm, dc = action
        if boat=='L': return (ml-dm, cl-dc, 'R')
        else:         return (ml+dm, cl+dc, 'L')

    def action_label(self, action):
        dm, dc = action
        p = ([f"{dm}M"] if dm else []) + ([f"{dc}C"] if dc else [])
        return "Move " + "+".join(p)

    def supports_bds(self):          return True
    def goal_state(self):            return (0, 0, 'R')
    def reverse_actions(self, s):    return self.actions(s)
    def reverse_result(self, s, a):  return self.result(s, a)

    def display_state(self, state):
        ml, cl, boat = state
        mr, cr = M-ml, C-cl
        b_l = "⛵" if boat=='L' else "  "
        b_r = "⛵" if boat=='R' else "  "
        row_m = "👤"*ml + "  "*(M-ml) + f"  {b_l}≈≈≈≈≈≈{b_r}  " + "👤"*mr
        row_c = "😈"*cl + "  "*(C-cl) + "          " + "😈"*cr
        return (
            f"  LEFT BANK              RIVER        RIGHT BANK\n"
            f"  M: {row_m}\n"
            f"  C: {row_c}\n"
            f"  [{ml}M {cl}C]  {'← boat' if boat=='L' else '       '}    "
            f"{'boat →' if boat=='R' else '      '}  [{mr}M {cr}C]"
        )
