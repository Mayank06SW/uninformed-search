"""
problems/tic_tac_toe.py
=======================
Tic-Tac-Toe — search for X's winning sequence from empty board.
X and O alternate; X moves first.

State   : 9-tuple of ' ','X','O'  (row-major, indices 0–8)
Initial : all spaces
Goal    : X has 3-in-a-row
BDS     : not practical
"""
from engine.problem import Problem

_WINS = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]
EMPTY = tuple([' ']*9)


def _winner(b):
    for a,x,c in _WINS:
        if b[a]==b[x]==b[c]!=' ': return b[a]
    return None

def _turn(b):
    return 'X' if b.count('X')==b.count('O') else 'O'


class TicTacToeProblem(Problem):

    def initial_state(self): return EMPTY
    def goal_test(self, s):  return _winner(s) == 'X'

    def actions(self, s):
        if _winner(s) or ' ' not in s: return []
        return [i for i,v in enumerate(s) if v==' ']

    def result(self, s, action):
        b = list(s); b[action] = _turn(s); return tuple(b)

    def action_label(self, action):
        r,c = divmod(action,3)
        return f"({r+1},{c+1})"

    def supports_bds(self): return False

    def display_state(self, state):
        def cell(i):
            v = state[i]
            return f' {v} ' if v!=' ' else f' {i} '
        rows = []
        for r in range(3):
            base = r*3
            rows.append("  " + "|".join(cell(base+c) for c in range(3)))
            if r < 2: rows.append("  ---+---+---")
        w = _winner(state)
        if w:   rows.append(f"\n  ★  {w} wins!")
        elif ' ' not in state: rows.append("\n  Draw.")
        return "\n".join(rows)
