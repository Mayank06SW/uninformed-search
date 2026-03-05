# Uninformed Search Strategies — Terminal Implementation v2

Artificial Intelligence course demonstration. - Individual Assignment
BFS, DFS, and their variants applied to five classical AI search problems.

---

## Members

| Name | Roll Number |
|---|---|
| Mayank Rao Ponnala | SE24UCSE026 |

---

## Concept

### Uninformed (Blind) Search

Uninformed search strategies have no additional information about states beyond the problem definition. They cannot estimate how far they are from the goal. They explore the state space purely by generating children, checking goal conditions, and managing frontiers.

```
BFS Family (breadth-based)          DFS Family (depth-based)
──────────────────────────          ────────────────────────────────
BFS   Breadth-First Search          DFS   Depth-First Search
UCS   Uniform-Cost Search           DLS   Depth-Limited Search
BDS   Bidirectional Search          IDDFS Iterative Deepening DFS
```

---

## Strategies

### 1. BFS — Breadth-First Search

FIFO queue. Explores all nodes at depth d before depth d+1. Guarantees the shortest path (fewest steps) for unit-cost problems.

| Complete | Optimal | Time | Space |
|---|---|---|---|
| Yes | Yes (unit costs) | O(b^d) | O(b^d) |

### 2. DFS — Depth-First Search

LIFO stack. Explores as deep as possible before backtracking. Memory-efficient; may find a non-optimal (longer) path.

| Complete | Optimal | Time | Space |
|---|---|---|---|
| Yes (finite acyclic) | No | O(b^m) | O(b·m) |

### 3. DLS — Depth-Limited Search *(DFS variant)*

DFS with a hard depth cutoff L. Prevents infinite loops in cyclic spaces.

| Complete | Optimal | Time | Space |
|---|---|---|---|
| Only if depth ≤ L | No | O(b^L) | O(b·L) |

### 4. IDDFS — Iterative Deepening DFS *(DFS variant)*

Runs DLS at increasing limits (0, 1, 2, …). Combines DFS memory efficiency with BFS solution quality.

| Complete | Optimal | Time | Space |
|---|---|---|---|
| Yes | Yes (unit costs) | O(b^d) | O(b·d) ★ |

### 5. UCS — Uniform-Cost Search *(BFS variant)*

Min-heap ordered by cumulative cost. Optimal for any non-negative step costs.

| Complete | Optimal | Time | Space |
|---|---|---|---|
| Yes | Yes | O(b^(1+C*/ε)) | O(b^(1+C*/ε)) |

### 6. BDS — Bidirectional Search *(BFS variant)*

Two simultaneous BFS — forward from initial state and backward from goal. Meets in the middle.

| Complete | Optimal | Time | Space |
|---|---|---|---|
| Yes | Yes (unit costs) | O(b^(d/2)) ★★ | O(b^(d/2)) |

---

## Architecture

```
+------------------------------------------------------------------+
|                    SEARCH ENGINE                                 |
|                                                                  |
|  Problem (abstract)                                              |
|    initial_state()   goal_test(s)                                |
|    actions(s)        result(s, a)       step_cost(s, a)          |
|    goal_state()      reverse_actions()  reverse_result()         |
|    display_state()   supports_bds()                              |
|         │                                                        |
|         ▼                                                        |
|  Node                                                            |
|    state · parent · action · depth · cost                        |
|    path_states()   path_actions()                                |
|         │                                                        |
|         ▼                                                        |
|  Strategy  (with node_limit + live progress_cb)                  |
|    BFS   → deque FIFO          optimal, high memory              |
|    DFS   → list  LIFO          low memory, any solution          |
|    DLS   → recursive + limit   avoids cycles                     |
|    IDDFS → DLS rising limit    optimal + low memory ★            |
|    UCS   → heapq min-cost      cost-optimal                      |
|    BDS   → two deques fwd+bwd  halves depth ★★                   |
|         │                                                        |
|         ▼                                                        |
|  Metrics                                                         |
|    nodes_expanded · nodes_generated · max_frontier               |
|    solution_depth · solution_cost   · elapsed_ms                 |
|    hit_node_limit (safety cap to prevent hangs)                  |
+------------------------------------------------------------------+
```

---

## Project Structure

```
uninformed-search/
│
├── main.py                    Entry point — full terminal UI
│
├── engine/
│   ├── node.py                Search node: state, parent, action, depth, cost
│   ├── problem.py             Abstract Problem base class
│   ├── metrics.py             Performance data per run
│   └── strategies.py          All 6 strategies with node limits + live callbacks
│
├── problems/
│   ├── water_jug.py           Milk & Water Jug (3 variants + custom)
│   ├── missionaries.py        Missionaries & Cannibals
│   ├── eight_queens.py        Eight Queens (N=8, column-by-column)
│   ├── tic_tac_toe.py         Tic-Tac-Toe (X wins from empty board)
│   └── eight_puzzle.py        8-Puzzle / Sliding Tiles  ★ NEW
│
└── compare/
    └── table.py               Table + analysis + ASCII bar chart
```

---

## Problems

### 1. Milk & Water Jug

Two jugs (A, B) with no measuring marks. Goal: get exactly GOAL litres using fill / empty / pour operations.

**State**: `(a, b)` | **BDS**: Supported

| Variant | A | B | Goal | BFS Depth |
|---|---|---|---|---|
| Classic | 4L | 3L | 2L | 4 |
| Medium | 5L | 3L | 4L | 6 |
| Hard | 8L | 5L | 6L | 6 |
| Custom | any | any | any | — |

### 2. Missionaries & Cannibals

3M + 3C cross a river. Boat: 1–2 people. Cannibals must never outnumber missionaries on either bank.

**State**: `(m_left, c_left, boat)` | **Goal**: `(0,0,'R')` | **BDS**: Supported

Optimal solution: 11 moves.

### 3. Eight Queens

Place 8 queens on an 8×8 board — no two share a row, column, or diagonal. Column-by-column formulation.

**State**: tuple of placed rows | **Goal**: all 8 queens placed safely

DFS finds a solution in 114 expansions. BFS needs 1,665.

### 4. Tic-Tac-Toe

Search for X's winning sequence from an empty board. X and O alternate.

**State**: 9-tuple of `' '/'X'/'O'` | **Goal**: X wins

BFS: shortest win in depth 5 (341 expansions). DFS: any win in 8 expansions.

### 5. 8-Puzzle (Sliding Tiles) ★ NEW

3×3 sliding tile puzzle. Slide tiles into the blank space to reach the goal configuration `1 2 3 / 4 5 6 / 7 8 _`.

**State**: 9-tuple (0 = blank) | **Goal**: `(1,2,3,4,5,6,7,8,0)` | **BDS**: Supported

| Variant | BFS Depth | DFS Depth | Best |
|---|---|---|---|
| Easy | 2 | 552 | BDS (2 exp) |
| Medium | 3 | 999 | BDS (5 exp) |
| Hard | ~20 | ~999 | BDS / IDDFS |

The 8-Puzzle dramatically illustrates the DFS problem — it gets lost in a very long path while BFS and BDS find the optimal solution immediately.

---

## Performance Summary

### Water Jug (Classic 4L+3L→2L)
| Strategy | Found | Depth | Expanded | Time |
|---|---|---|---|---|
| BFS | ✔ | 4 | 8 | 0.05ms |
| DFS | ✔ | 6 | 7 | 0.03ms |
| IDDFS | ✔ | 4 | 25 | 0.07ms |
| **BDS** | **✔** | **2** | **2** | **0.01ms** |

### Eight Queens
| Strategy | Found | Depth | Expanded |
|---|---|---|---|
| BFS | ✔ | 8 | 1,665 |
| **DFS** | **✔** | **8** | **114** |
| IDDFS | ✔ | 8 | 3,656 |

### 8-Puzzle (Easy)
| Strategy | Found | Depth | Expanded |
|---|---|---|---|
| **BFS** | **✔** | **2** | **3** |
| DFS | ✔ | 552 | 553 |
| IDDFS | ✔ | 2 | 4 |
| **BDS** | **✔** | **2** | **2** |

---

## New in v2

- **8-Puzzle problem** — 3 presets (easy/medium/hard) + random generation
- **Node limit safety cap** — all strategies stop gracefully instead of hanging
- **Live progress callback** — spinner + live expansion counter during search
- **Interactive step viewer** — navigate solution paths with N/P/Q/F/L keys
- **ASCII bar chart** — visual comparison of node expansions across strategies
- **Session history** — tracks every problem run this session (menu option 8)
- **Strategy reference guide** — full theory, complexity, and best-use case in-terminal

---

## Setup

No external libraries required. Pure Python standard library.

```bash
cd uninformed-search
python main.py
```

### Clone

```bash
git clone https://github.com/Mayank06SW/uninformed-search.git
cd uninformed-search
python main.py
```

### Menu

```
  [1]  Milk & Water Jug Problem       — 3 variants + custom
  [2]  Missionaries & Cannibals       — classic river crossing
  [3]  Eight Queens                   — N=8 chessboard
  [4]  Tic-Tac-Toe                    — X wins from empty board
  [5]  8-Puzzle (Sliding Tiles) ★ NEW — 3 presets + random
  [6]  Compare All Problems           — all strategies × all 5 problems
  [7]  Strategy Reference Guide       — theory, complexity, best-use
  [8]  Session History                — what you've run this session
  [Q]  Quit
```

After each run: formatted comparison table → 6-metric analysis → ASCII bar chart → interactive step viewer.

---

## Extending

**Add a new problem:**
```
1. Create a file in problems/
2. Inherit from engine.problem.Problem
3. Implement: initial_state, goal_test, actions, result, display_state
4. Optionally add goal_state + reverse_* for BDS support
5. Add to main.py menu
```

**Add a new strategy:**
```
1. Add a function to engine/strategies.py
2. Accept (problem, node_limit, progress_cb, **kwargs)
3. Return (Node | None, Metrics)
4. Add to STRATEGIES dict and main.py _RUNS list
```

---

## References

- Russell, S. & Norvig, P. *Artificial Intelligence: A Modern Approach*, 4th Ed. Chapter 3: Solving Problems by Searching.
- Korf, R. E. (1985). Depth-first iterative-deepening. *Artificial Intelligence*, 27(1), 97–109.
- Pohl, I. (1971). Bi-directional search. *Machine Intelligence*, 6, 127–140.
