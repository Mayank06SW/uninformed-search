"""
problems/eight_queens.py
=========================
Eight Queens Problem
Place N queens on an N×N board — no two share row, column, or diagonal.
Column-by-column formulation eliminates column conflicts by construction.

State   : tuple of length 0..N  (state[col] = row)
Initial : ()
Goal    : len(state) == N
BDS     : not applicable
"""
from engine.problem import Problem

N = 8


class EightQueensProblem(Problem):

    def initial_state(self): return ()
    def goal_test(self, s):  return len(s) == N

    def actions(self, s):
        col = len(s)
        if col >= N: return []
        return [r for r in range(N) if self._ok(s, col, r)]

    def _ok(self, s, col, row):
        for c, r in enumerate(s):
            if r == row or abs(r-row) == abs(c-col): return False
        return True

    def result(self, s, action): return s + (action,)
    def action_label(self, action): return f"Row {action+1}"
    def supports_bds(self): return False

    def display_state(self, state):
        COLS = "ABCDEFGH"[:N]
        lines = []
        for row in range(N):
            rank = N - row
            line = f"  {rank} "
            for col in range(N):
                if col < len(state) and state[col] == row:
                    line += " Q "
                else:
                    line += "░░░" if (row+col)%2==0 else "▓▓▓"
            lines.append(line)
        lines.append("    " + "".join(f" {c} " for c in COLS))
        if len(state) == N:
            positions = "  →  " + "  ".join(
                f"{COLS[c]}{N-state[c]}" for c in range(N)
            )
            lines.append(positions)
        return "\n".join(lines)
