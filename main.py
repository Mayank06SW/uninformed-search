"""
main.py — Entry point.

Uninformed Search Strategies — Terminal Implementation  v2
Artificial Intelligence — Individual Assignment

Run:   python main.py
"""
import sys, os, time, threading

# ── terminal colours ──────────────────────────────────────────────────────────

class C:
    R="\033[0m"; B="\033[1m"; DM="\033[2m"; IT="\033[3m"
    RED="\033[31m"; GRN="\033[32m"; YLW="\033[33m"
    BLU="\033[34m"; MAG="\033[35m"; CYN="\033[36m"
    WHT="\033[37m"; GRY="\033[90m"

def co(col, t): return f"{col}{t}{C.R}"
def clr():      os.system("cls" if os.name=="nt" else "clear")
def line(ch="─",n=72,col=C.GRY): print(co(col,ch*n))
def pause(m="  Press ENTER to continue…"): input(co(C.GRY,m))

def ask(prompt, col=C.B+C.WHT):
    try:    return input(f"\n  {co(col,'▶')}  {prompt}  ").strip()
    except: print(); return "q"

# ── imports ───────────────────────────────────────────────────────────────────

from engine.strategies import bfs, dfs, dls, iddfs, ucs, bds
from engine.metrics    import Metrics
from compare.table     import print_table, print_analysis, print_bar_chart

from problems.water_jug    import WaterJugProblem,   VARIANTS as WJ_VARS
from problems.missionaries import MissionariesProblem
from problems.eight_queens import EightQueensProblem
from problems.tic_tac_toe  import TicTacToeProblem
from problems.eight_puzzle import EightPuzzleProblem, PRESETS as EP_PRESETS, random_puzzle

# ── session state ─────────────────────────────────────────────────────────────

class Session:
    def __init__(self):
        self.history = []   # list of (problem_label, metrics_list)

    def record(self, label, metrics_list):
        self.history.append((label, metrics_list))

    def summary_line(self):
        if not self.history:
            return co(C.GRY, "  No problems run yet this session.")
        parts = [co(C.GRY, "  Session: ")]
        for label, ml in self.history[-3:]:
            solved = sum(1 for m in ml if m.found)
            parts.append(co(C.YLW, f"{label}") + co(C.GRY, f"({solved}/6) "))
        return "".join(parts)

SESSION = Session()

# ── live progress bar ─────────────────────────────────────────────────────────

_spinner = ["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"]
_spin_i  = [0]

def _progress_cb(m: Metrics):
    sp = _spinner[_spin_i[0] % len(_spinner)]
    _spin_i[0] += 1
    print(f"  {co(C.GRY, sp)}  {m.strategy:<6}  "
          f"expanded={m.nodes_expanded:<7}  "
          f"frontier={m.max_frontier:<6}  "
          f"depth={m.max_depth_seen}      ", end="\r")

# ── strategy runner ───────────────────────────────────────────────────────────

_RUNS = [
    ("BFS",   bfs,   {}),
    ("DFS",   dfs,   {}),
    ("DLS",   dls,   {"limit": 15}),
    ("IDDFS", iddfs, {"max_limit": 50}),
    ("UCS",   ucs,   {}),
    ("BDS",   bds,   {}),
]

def run_all(problem, dls_limit=15, iddfs_max=50, node_limit=200_000,
            show_progress=True):
    runs = [
        ("BFS",   bfs,   {}),
        ("DFS",   dfs,   {}),
        ("DLS",   dls,   {"limit": dls_limit}),
        ("IDDFS", iddfs, {"max_limit": iddfs_max}),
        ("UCS",   ucs,   {}),
        ("BDS",   bds,   {}),
    ]
    results = []
    _spin_i[0] = 0

    for name, fn, kw in runs:
        cb = _progress_cb if show_progress else None
        kw2 = {**kw, "node_limit": node_limit, "progress_cb": cb}
        node, m = fn(problem, **kw2)
        m.strategy     = name
        m.problem_name = type(problem).__name__
        results.append((node, m))

        # clear spinner line, print result
        print(" " * 72, end="\r")
        if m.hit_node_limit:
            status = co(C.YLW, "⚠ node limit")
            dep    = "—"
        elif m.found:
            status = co(C.GRN, "✔ found      ")
            dep    = str(m.solution_depth)
        else:
            status = co(C.RED, "✘ no solution")
            dep    = "—"

        print(f"  {co(C.B+C.YLW, f'{name:<6}')}  {status}  "
              f"depth={dep:<4}  expanded={m.nodes_expanded:<7}  "
              f"{m.elapsed_ms:.3f}ms")

    return results

# ── interactive step viewer ───────────────────────────────────────────────────

def view_solution_interactive(node, problem, strategy_name):
    """Navigate solution path step-by-step with N/P/Q keys."""
    clr()
    if node is None:
        print(co(C.RED, f"\n  {strategy_name} — no solution found."))
        pause(); return

    states  = node.path_states()
    actions = node.path_actions()
    total   = len(states)
    idx     = [0]

    def render(i):
        clr()
        line("═", col=C.B+C.CYN)
        print(co(C.B+C.CYN,
            f"  {strategy_name}  —  Step {i} / {total-1}"
            f"  (cost={int(node.cost)}  depth={node.depth})"))
        line("═", col=C.B+C.CYN)
        print()

        if i == 0:
            print(co(C.GRY, "  ┌── Initial State " + "─"*38))
        else:
            lbl = problem.action_label(actions[i-1])
            bar = "─" * max(0, 40 - len(lbl))
            print(co(C.YLW, f"  ┌── Step {i}: {lbl} {bar}"))

        print()
        for ln in problem.display_state(states[i]).split("\n"):
            print(ln)
        print()
        print(co(C.GRY, "  └" + "─"*57))
        print()

        # progress bar
        pct   = i / max(total-1, 1)
        filled= int(pct * 40)
        bar   = "█"*filled + "░"*(40-filled)
        print(f"  [{bar}]  {i}/{total-1}")
        print()
        print(co(C.GRY,
            "  N/→  next step    P/←  previous step    "
            "F  first    L  last    Q  quit"))

    render(0)
    while True:
        ch = ask("", col=C.GRY).upper()
        if ch in ("N",""):    idx[0] = min(idx[0]+1, total-1)
        elif ch == "P":       idx[0] = max(idx[0]-1, 0)
        elif ch == "F":       idx[0] = 0
        elif ch == "L":       idx[0] = total-1
        elif ch in ("Q",""):  break
        render(idx[0])

# ── solution picker ───────────────────────────────────────────────────────────

def pick_solution(results, problem, title):
    while True:
        clr()
        line("─", col=C.CYN)
        print(co(C.B+C.CYN, f"  {title}  —  View Solution Path"))
        line("─", col=C.CYN)
        print()

        for i, (name, _, _) in enumerate(_RUNS, 1):
            m = next((m for _, m in results if m.strategy == name), None)
            if not m: continue
            if m.found:
                icon = co(C.GRN, "✔")
                info = f"depth={m.solution_depth}  cost={int(m.solution_cost)}  expanded={m.nodes_expanded}"
            elif m.hit_node_limit:
                icon = co(C.YLW, "⚠")
                info = "hit node limit"
            else:
                icon = co(C.RED, "✘")
                info = "no solution"
            print(f"    {co(C.B+C.YLW,str(i))}.  {icon}  {name:<6}  {info}")

        print(f"\n    {co(C.B+C.YLW,'A')}.  View all solutions in sequence")
        print(f"    {co(C.B+C.YLW,'Q')}.  Back")
        print()

        ch = ask("Select strategy to view", col=C.YLW).upper()
        if ch == "Q": return
        elif ch == "A":
            for name, _, _ in _RUNS:
                node = next((n for n,m in results if m.strategy==name), None)
                view_solution_interactive(node, problem, name)
        elif ch.isdigit() and 1 <= int(ch) <= len(_RUNS):
            name = _RUNS[int(ch)-1][0]
            node = next((n for n,m in results if m.strategy==name), None)
            view_solution_interactive(node, problem, name)
        else:
            print(co(C.YLW,"  Invalid.")); time.sleep(0.5)

# ── problem description box ───────────────────────────────────────────────────

def desc_box(lines, col=C.GRY):
    w = max(len(l) for l in lines) + 4
    print(co(col, "  ┌" + "─"*w + "┐"))
    for l in lines:
        pad = w - len(l) - 2
        print(co(col, "  │  ") + l + " "*pad + co(col,"  │"))
    print(co(col, "  └" + "─"*w + "┘"))
    print()

# ── results display helper ────────────────────────────────────────────────────

def show_results(results, problem, title, bar_metric="nodes_expanded"):
    print()
    print_table([m for _,m in results], title)
    print_analysis([m for _,m in results])
    print_bar_chart([m for _,m in results],
                    metric=bar_metric, label="Nodes Expanded")
    SESSION.record(title, [m for _,m in results])
    pick_solution(results, problem, title)


# ══════════════════════════════════════════════════════════════════════════════
# Problem 1 — Water Jug
# ══════════════════════════════════════════════════════════════════════════════

def menu_water_jug():
    while True:
        clr()
        line("═", col=C.B+C.BLU)
        print(co(C.B+C.BLU, "  PROBLEM 1  —  Milk & Water Jug"))
        line("═", col=C.B+C.BLU)
        print()
        desc_box([
            "Two jugs with no measuring marks.",
            "Operations: fill, empty, pour A→B, pour B→A.",
            "Goal: get exactly GOAL litres into either jug.",
            "BDS supported — smallest search space.",
        ], col=C.BLU)

        for i, (name, (ca,cb,g)) in enumerate(WJ_VARS.items(), 1):
            print(f"    {co(C.B+C.YLW,str(i))}.  {name:<10} "
                  f"Jug A={ca}L  Jug B={cb}L  Goal={g}L")
        print(f"    {co(C.B+C.YLW,'4')}.  Custom — enter your own sizes")
        print(f"    {co(C.B+C.YLW,'Q')}.  Back")
        print()

        ch = ask("Select variant", col=C.YLW).upper()
        if ch == "Q": return
        elif ch == "4":
            prob = _custom_jug()
            if prob: _run_wj(prob, "Custom")
        elif ch.isdigit() and 1 <= int(ch) <= 3:
            items = list(WJ_VARS.items())
            name, (ca,cb,g) = items[int(ch)-1]
            _run_wj(WaterJugProblem(ca,cb,g), name)
        else:
            print(co(C.YLW,"  Invalid.")); time.sleep(0.5)


def _custom_jug():
    def get(p, lo=1, hi=20):
        while True:
            v = ask(p, col=C.YLW)
            if v.upper()=="Q": return None
            if v.isdigit() and lo<=int(v)<=hi: return int(v)
            print(co(C.RED, f"  Enter {lo}–{hi}."))
    ca = get("Jug A capacity (1–20):"); 
    if not ca: return None
    cb = get("Jug B capacity (1–20):");
    if not cb: return None
    g  = get(f"Goal (1–{max(ca,cb)}):", lo=1, hi=max(ca,cb))
    if not g:  return None
    return WaterJugProblem(ca, cb, g)


def _run_wj(prob, label):
    clr()
    line("─", col=C.BLU)
    print(co(C.B+C.BLU,
        f"  Water Jug ({label})  A={prob.cap_a}L  B={prob.cap_b}L  Goal={prob.goal}L"))
    line("─", col=C.BLU); print()
    results = run_all(prob, dls_limit=12, iddfs_max=20)
    show_results(results, prob, f"Water Jug ({label})")


# ══════════════════════════════════════════════════════════════════════════════
# Problem 2 — Missionaries & Cannibals
# ══════════════════════════════════════════════════════════════════════════════

def menu_missionaries():
    clr()
    line("═", col=C.B+C.RED)
    print(co(C.B+C.RED, "  PROBLEM 2  —  Missionaries & Cannibals"))
    line("═", col=C.B+C.RED); print()
    desc_box([
        "3 missionaries + 3 cannibals must cross a river.",
        "Boat holds 1–2 people; at least 1 must ride.",
        "Cannibals must NEVER outnumber missionaries on either bank.",
        "State: (m_left, c_left, boat_side)",
        "Goal : (0, 0, R) — all safely across.",
    ], col=C.RED)
    prob = MissionariesProblem()
    line("─", col=C.RED); print()
    results = run_all(prob, dls_limit=20, iddfs_max=20)
    show_results(results, prob, "Missionaries & Cannibals")


# ══════════════════════════════════════════════════════════════════════════════
# Problem 3 — Eight Queens
# ══════════════════════════════════════════════════════════════════════════════

def menu_eight_queens():
    clr()
    line("═", col=C.B+C.MAG)
    print(co(C.B+C.MAG, "  PROBLEM 3  —  Eight Queens"))
    line("═", col=C.B+C.MAG); print()
    desc_box([
        "Place 8 queens on an 8×8 board — none attack each other.",
        "Formulation: one queen per column, placed left to right.",
        "Actions: choose a safe row for the next column.",
        "BFS/UCS expand 1000+ nodes here; DFS finds solution in ~114.",
    ], col=C.MAG)

    prob = EightQueensProblem()
    line("─", col=C.MAG); print()
    # cap BFS/UCS to prevent hangs on large tree
    results = run_all(prob, dls_limit=8, iddfs_max=8, node_limit=5000)

    # show DFS board inline
    dfs_node = next((n for n,m in results if m.strategy=="DFS" and m.found), None)
    if dfs_node:
        print(co(C.B+C.MAG, "\n  DFS Solution Board:\n"))
        print(prob.display_state(dfs_node.state)); print()

    show_results(results, prob, "Eight Queens")


# ══════════════════════════════════════════════════════════════════════════════
# Problem 4 — Tic-Tac-Toe
# ══════════════════════════════════════════════════════════════════════════════

def menu_tictactoe():
    clr()
    line("═", col=C.B+C.GRN)
    print(co(C.B+C.GRN, "  PROBLEM 4  —  Tic-Tac-Toe"))
    line("═", col=C.B+C.GRN); print()
    desc_box([
        "Find a winning move sequence for X from an empty board.",
        "X and O alternate; X moves first.",
        "Goal: X achieves 3-in-a-row.",
        "BFS finds the shortest (depth-5) winning sequence.",
        "DFS finds any win in just 8 node expansions.",
    ], col=C.GRN)

    prob = TicTacToeProblem()
    line("─", col=C.GRN); print()
    results = run_all(prob, dls_limit=9, iddfs_max=9)

    # inline BFS path
    bfs_node = next((n for n,m in results if m.strategy=="BFS" and m.found), None)
    if bfs_node:
        states  = bfs_node.path_states()
        actions = bfs_node.path_actions()
        print(co(C.B+C.GRN,
            f"\n  BFS Shortest Win for X  ({len(actions)} moves):\n"))
        cols = []
        for i, state in enumerate(states):
            header = "Initial" if i==0 else f"Move {i}"
            if i > 0:
                pos = actions[i-1]
                mover = "X" if i%2==1 else "O"
                header = f"Move {i}: {mover}→{prob.action_label(pos)}"
            board_lines = prob.display_state(state).split("\n")
            cols.append((header, board_lines))

        # print 3 columns per row
        for start in range(0, len(cols), 3):
            group = cols[start:start+3]
            for header, _ in group:
                print(f"  {co(C.YLW, header):<30}", end="")
            print()
            max_lines = max(len(bl) for _, bl in group)
            for li in range(max_lines):
                for _, board_lines in group:
                    cell = board_lines[li] if li < len(board_lines) else ""
                    print(f"  {cell:<28}", end="")
                print()
            print()

    show_results(results, prob, "Tic-Tac-Toe")


# ══════════════════════════════════════════════════════════════════════════════
# Problem 5 — 8-Puzzle (NEW)
# ══════════════════════════════════════════════════════════════════════════════

def menu_eight_puzzle():
    while True:
        clr()
        line("═", col=C.B+C.CYN)
        print(co(C.B+C.CYN, "  PROBLEM 5  —  8-Puzzle (Sliding Tiles)  ★ NEW"))
        line("═", col=C.B+C.CYN); print()
        desc_box([
            "3×3 grid with tiles 1–8 and one blank (0).",
            "Slide a tile into the blank space.",
            "Goal: reach  1 2 3 / 4 5 6 / 7 8 _",
            "BDS is most efficient; BFS guarantees shortest path.",
            "Hard variant needs ~20 moves — great for IDDFS comparison.",
        ], col=C.CYN)

        presets = list(EP_PRESETS.items())
        for i, (name, _) in enumerate(presets, 1):
            print(f"    {co(C.B+C.YLW,str(i))}.  {name}")
        print(f"    {co(C.B+C.YLW,'4')}.  Random puzzle")
        print(f"    {co(C.B+C.YLW,'Q')}.  Back")
        print()

        ch = ask("Select variant", col=C.YLW).upper()
        if ch == "Q": return
        elif ch == "4":
            state = random_puzzle(moves=10)
            _run_puzzle(EightPuzzleProblem(state), "Random")
        elif ch.isdigit() and 1 <= int(ch) <= 3:
            name, state = presets[int(ch)-1]
            _run_puzzle(EightPuzzleProblem(state), name)
        else:
            print(co(C.YLW,"  Invalid.")); time.sleep(0.5)


def _run_puzzle(prob, label):
    clr()
    line("─", col=C.CYN)
    print(co(C.B+C.CYN, f"  8-Puzzle ({label})"))
    line("─", col=C.CYN); print()
    print(co(C.GRY, "  Initial state:"))
    print(prob.display_state(prob.initial_state())); print()
    results = run_all(prob, dls_limit=25, iddfs_max=25, node_limit=100_000)
    show_results(results, prob, f"8-Puzzle ({label})")


# ══════════════════════════════════════════════════════════════════════════════
# Cross-problem comparison
# ══════════════════════════════════════════════════════════════════════════════

def menu_compare_all():
    clr()
    line("═", col=C.B+C.CYN)
    print(co(C.B+C.CYN, "  FULL COMPARISON  —  All Problems × All Strategies"))
    line("═", col=C.B+C.CYN); print()
    print(co(C.GRY,"  Running all 6 strategies on all 5 problems…\n"))

    problems = [
        ("Water Jug",        WaterJugProblem(4,3,2),         dict(dls_limit=12,iddfs_max=20,node_limit=50_000)),
        ("Missionaries",     MissionariesProblem(),           dict(dls_limit=15,iddfs_max=20,node_limit=50_000)),
        ("Eight Queens",     EightQueensProblem(),            dict(dls_limit=8, iddfs_max=8, node_limit=5_000)),
        ("Tic-Tac-Toe",      TicTacToeProblem(),              dict(dls_limit=9, iddfs_max=9, node_limit=50_000)),
        ("8-Puzzle (Medium)",EightPuzzleProblem(),            dict(dls_limit=25,iddfs_max=25,node_limit=100_000)),
    ]

    all_results = {}
    for pname, prob, kw in problems:
        print(co(C.B+C.YLW, f"\n  ── {pname} ──"))
        all_results[pname] = run_all(prob, show_progress=True, **kw)

    clr()
    line("═", col=C.B+C.CYN)
    print(co(C.B+C.CYN, "  RESULTS\n"))

    for pname, prob, _ in problems:
        results = all_results[pname]
        print_table([m for _,m in results], pname)
        print_analysis([m for _,m in results])
        print_bar_chart([m for _,m in results], label=f"Nodes Expanded — {pname}")

    SESSION.record("Compare All", [m for _,results in all_results.items() for _,m in results])
    pause()


# ══════════════════════════════════════════════════════════════════════════════
# Strategy reference guide
# ══════════════════════════════════════════════════════════════════════════════

def menu_theory():
    clr()
    line("═", col=C.B+C.YLW)
    print(co(C.B+C.YLW, "  STRATEGY REFERENCE GUIDE"))
    line("═", col=C.B+C.YLW)

    entries = [
        ("BFS — Breadth-First Search", "BFS Family",
         "FIFO queue. Explores all nodes at depth d before depth d+1.",
         [("Complete",  "Yes"),
          ("Optimal",   "Yes (unit costs)"),
          ("Time",      "O(b^d)"),
          ("Space",     "O(b^d) — stores entire frontier"),
          ("Best for",  "Small spaces, shortest path required")]),

        ("DFS — Depth-First Search", "DFS Family",
         "LIFO stack. Goes as deep as possible before backtracking.",
         [("Complete",  "Yes (finite acyclic graphs)"),
          ("Optimal",   "No — may find longer path"),
          ("Time",      "O(b^m)"),
          ("Space",     "O(b·m) — only current path stored ★"),
          ("Best for",  "Large/deep spaces, any solution acceptable")]),

        ("DLS — Depth-Limited Search", "DFS variant",
         "DFS with a hard depth cutoff L. Prevents infinite loops.",
         [("Complete",  "Only if solution depth ≤ L"),
          ("Optimal",   "No"),
          ("Time",      "O(b^L)"),
          ("Space",     "O(b·L)"),
          ("Best for",  "Cyclic spaces with known solution depth")]),

        ("IDDFS — Iterative Deepening DFS", "DFS variant",
         "Runs DLS at limits 0,1,2,… Combines BFS quality with DFS memory.",
         [("Complete",  "Yes"),
          ("Optimal",   "Yes (unit costs)"),
          ("Time",      "O(b^d) — repeated work is b/(b-1) factor"),
          ("Space",     "O(b·d) ★★ best of both worlds"),
          ("Best for",  "General purpose when depth is unknown")]),

        ("UCS — Uniform-Cost Search", "BFS variant",
         "Min-heap by cumulative cost. Optimal for non-negative step costs.",
         [("Complete",  "Yes (non-negative costs)"),
          ("Optimal",   "Yes — truly cost-optimal"),
          ("Time",      "O(b^(1+C*/ε))"),
          ("Space",     "O(b^(1+C*/ε))"),
          ("Best for",  "Variable step costs; identical to BFS for unit costs")]),

        ("BDS — Bidirectional Search", "BFS variant",
         "Two BFS meet in the middle. Halves effective depth.",
         [("Complete",  "Yes"),
          ("Optimal",   "Yes (unit costs)"),
          ("Time",      "O(b^(d/2)) ★★ dramatic saving"),
          ("Space",     "O(b^(d/2))"),
          ("Best for",  "Problems with a concrete, reachable goal state")]),
    ]

    for name, family, desc, props in entries:
        print()
        print(co(C.B+C.CYN, f"  ▸ {name}"))
        print(co(C.GRY,      f"    Family: {family}"))
        print(co(C.IT+C.WHT, f"    {desc}"))
        for key, val in props:
            print(f"      {co(C.GRY, f'{key:<12}')}  {val}")

    print()
    line(col=C.GRY)
    pause()


# ══════════════════════════════════════════════════════════════════════════════
# Session history
# ══════════════════════════════════════════════════════════════════════════════

def menu_history():
    clr()
    line("═", col=C.B+C.YLW)
    print(co(C.B+C.YLW, "  SESSION HISTORY"))
    line("═", col=C.B+C.YLW); print()

    if not SESSION.history:
        print(co(C.GRY, "  Nothing run yet this session.")); print()
        pause(); return

    for idx, (label, ml) in enumerate(SESSION.history, 1):
        solved   = [m for m in ml if m.found]
        best     = min(solved, key=lambda m: m.nodes_expanded) if solved else None
        print(co(C.B+C.YLW, f"  {idx}. {label}"))
        print(co(C.GRY, f"     Strategies run: {len(ml)}   "
                         f"Solved: {len(solved)}/{len(ml)}"))
        if best:
            print(co(C.GRY, f"     Fewest expansions: {best.strategy} "
                             f"({best.nodes_expanded} nodes, depth {best.solution_depth})"))
        print()

    line(col=C.GRY)
    pause()


# ══════════════════════════════════════════════════════════════════════════════
# Main menu
# ══════════════════════════════════════════════════════════════════════════════

def banner():
    clr()
    line("═", col=C.B+C.CYN)
    print(co(C.B+C.CYN, "  UNINFORMED SEARCH STRATEGIES  v2"))
    print(co(C.GRY,     "  BFS · DFS · DLS · IDDFS · UCS · BDS"))
    print(co(C.GRY,     "  Artificial Intelligence — Individual Assignment"))
    line("═", col=C.B+C.CYN)
    print()
    print(SESSION.summary_line())
    print()


def main():
    while True:
        banner()
        print(co(C.B, "  SELECT A PROBLEM\n"))
        menu = [
            ("1", "Milk & Water Jug Problem",       "3 variants + custom"),
            ("2", "Missionaries & Cannibals",        "classic river crossing"),
            ("3", "Eight Queens",                    "N=8 chessboard"),
            ("4", "Tic-Tac-Toe",                     "X wins from empty board"),
            ("5", "8-Puzzle (Sliding Tiles)  ★ NEW", "3 presets + random"),
            ("6", "Compare All Problems",            "all strategies × all 5 problems"),
            ("7", "Strategy Reference Guide",        "theory, complexity, best-use"),
            ("8", "Session History",                 "what you've run this session"),
            ("Q", "Quit",                            ""),
        ]
        for key, label, hint in menu:
            h = co(C.GRY, f"  — {hint}") if hint else ""
            print(f"    {co(C.B+C.YLW, f'[{key}]')}  {label}{h}")
        print()
        line(col=C.GRY)

        ch = ask("Select", col=C.B+C.WHT).upper()

        if   ch == "1": menu_water_jug()
        elif ch == "2": menu_missionaries()
        elif ch == "3": menu_eight_queens()
        elif ch == "4": menu_tictactoe()
        elif ch == "5": menu_eight_puzzle()
        elif ch == "6": menu_compare_all()
        elif ch == "7": menu_theory()
        elif ch == "8": menu_history()
        elif ch in ("Q","QUIT","EXIT"):
            clr(); banner()
            print(co(C.GRY, "  Goodbye.\n")); sys.exit(0)
        else:
            print(co(C.YLW, "  Invalid selection.")); time.sleep(0.7)


if __name__ == "__main__":
    main()
