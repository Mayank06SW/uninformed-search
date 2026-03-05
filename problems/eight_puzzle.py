"""
problems/eight_puzzle.py
========================
8-Puzzle (Sliding Tile) Problem  ← NEW in v2
3×3 grid with tiles 1–8 and one blank (0).
Slide a tile into the blank. Goal: reach the sorted configuration.

      Initial (example)       Goal
      ┌───┬───┬───┐       ┌───┬───┬───┐
      │ 7 │ 2 │ 4 │       │ 1 │ 2 │ 3 │
      ├───┼───┼───┤  →→→  ├───┼───┼───┤
      │ 5 │ 0 │ 6 │       │ 4 │ 5 │ 6 │
      ├───┼───┼───┤       ├───┼───┼───┤
      │ 8 │ 3 │ 1 │       │ 7 │ 8 │ 0 │
      └───┴───┴───┘       └───┴───┴───┘

State   : 9-tuple (row-major); 0 = blank
Actions : 'up','down','left','right'  — direction blank moves
Goal    : (1,2,3,4,5,6,7,8,0)
BDS     : supported

Difficulty presets (solvable):
  easy    : 1 move from goal
  medium  : 5 moves from goal
  hard    : 15 moves from goal
"""
from engine.problem import Problem
import random

GOAL_STATE = (1,2,3,4,5,6,7,8,0)

# Neighbour indices for each position
_MOVES = {
    0:[1,3],  1:[0,2,4],  2:[1,5],
    3:[0,4,6],4:[1,3,5,7],5:[2,4,8],
    6:[3,7],  7:[4,6,8],  8:[5,7],
}

PRESETS = {
    "Easy"  : (1,2,3,4,5,6,0,7,8),      # blank at pos 6, 2 moves
    "Medium": (1,2,3,0,4,6,7,5,8),      # ~5 moves
    "Hard"  : (7,2,4,5,0,6,8,3,1),      # ~20 moves
}


def _solvable(state):
    """Count inversions — puzzle is solvable iff inversions are even."""
    tiles = [t for t in state if t != 0]
    inv = sum(1 for i in range(len(tiles))
              for j in range(i+1, len(tiles)) if tiles[i] > tiles[j])
    return inv % 2 == 0


def random_puzzle(moves=10):
    """Generate a solvable puzzle by shuffling from goal."""
    state = list(GOAL_STATE)
    blank = state.index(0)
    prev = -1
    for _ in range(moves):
        neighbours = [n for n in _MOVES[blank] if n != prev]
        nb = random.choice(neighbours)
        state[blank], state[nb] = state[nb], state[blank]
        prev, blank = blank, nb
    return tuple(state)


class EightPuzzleProblem(Problem):

    def __init__(self, initial=None):
        if initial is None:
            initial = PRESETS["Medium"]
        if not _solvable(initial):
            raise ValueError("Unsolvable puzzle configuration.")
        self._initial = initial

    def initial_state(self):  return self._initial
    def goal_test(self, s):   return s == GOAL_STATE

    def actions(self, s):
        blank = s.index(0)
        acts = []
        for nb in _MOVES[blank]:
            br, bc = divmod(blank, 3)
            nr, nc = divmod(nb, 3)
            if nr < br: acts.append('up')
            elif nr > br: acts.append('down')
            elif nc < bc: acts.append('left')
            else: acts.append('right')
        return acts

    def result(self, s, action):
        state = list(s)
        blank = state.index(0)
        br, bc = divmod(blank, 3)
        dr = {'up':-1,'down':1,'left':0,'right':0}[action]
        dc = {'up':0,'down':0,'left':-1,'right':1}[action]
        nb = (br+dr)*3 + (bc+dc)
        if nb < 0 or nb > 8: return s   # shouldn't happen if actions() is correct
        state[blank], state[nb] = state[nb], state[blank]
        return tuple(state)

    def action_label(self, action):
        return f"Slide {action}"

    # ── BDS support ───────────────────────────────────────────────────────────
    def supports_bds(self):          return True
    def goal_state(self):            return GOAL_STATE

    def reverse_actions(self, s):    return self.actions(s)
    def reverse_result(self, s, a):  return self.result(s, a)

    # ── display ───────────────────────────────────────────────────────────────
    def display_state(self, state):
        lines = ["  ┌───┬───┬───┐"]
        for row in range(3):
            cells = []
            for col in range(3):
                v = state[row*3+col]
                cells.append(f" {v if v else ' '} ")
            lines.append("  │" + "│".join(cells) + "│")
            if row < 2:
                lines.append("  ├───┼───┼───┤")
        lines.append("  └───┴───┴───┘")
        if state == GOAL_STATE:
            lines.append("  ★  Goal reached!")
        return "\n".join(lines)
