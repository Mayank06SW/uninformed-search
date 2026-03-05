"""
engine/strategies.py
====================
Six uninformed search strategies with node limits and optional
live progress callbacks.

BFS Family              DFS Family
──────────────────      ──────────────────────────────
BFS  Breadth-First      DFS   Depth-First
UCS  Uniform-Cost       DLS   Depth-Limited
BDS  Bidirectional      IDDFS Iterative Deepening

Every strategy:
    fn(problem, node_limit, progress_cb, **kwargs) → (Node|None, Metrics)

node_limit   : int — stop after this many expansions (0 = unlimited)
progress_cb  : callable(metrics) called every 500 expansions (can be None)
"""
from __future__ import annotations
import heapq
from collections import deque
from engine.node    import Node
from engine.problem import Problem
from engine.metrics import Metrics

_CUTOFF   = object()
_DEFAULT_LIMIT = 200_000   # safety cap for all strategies


# ── shared ────────────────────────────────────────────────────────────────────

def _children(node: Node, problem: Problem, m: Metrics):
    for action in problem.actions(node.state):
        s2    = problem.result(node.state, action)
        cost  = node.cost + problem.step_cost(node.state, action)
        child = Node(s2, node, action, cost)
        m.nodes_generated += 1
        m.max_depth_seen   = max(m.max_depth_seen, child.depth)
        yield child


def _tick(m: Metrics, cb):
    if cb and m.nodes_expanded % 500 == 0 and m.nodes_expanded > 0:
        cb(m)


# ══════════════════════════════════════════════════════════════════════════════
# 1. BFS
# ══════════════════════════════════════════════════════════════════════════════

def bfs(problem: Problem, node_limit=_DEFAULT_LIMIT, progress_cb=None, **_):
    """
    FIFO queue — shallowest-first exploration.
    Complete and optimal for unit-cost problems.
    Time & Space: O(b^d)
    """
    m = Metrics(strategy="BFS", problem_name=type(problem).__name__)
    m.start()

    root = Node(problem.initial_state())
    if problem.goal_test(root.state):
        m.found=True; m.solution_depth=0; m.solution_cost=0; m.stop(); return root,m

    frontier = deque([root])
    explored = {root.state}

    while frontier:
        if node_limit and m.nodes_expanded >= node_limit:
            m.hit_node_limit = True; break
        m.max_frontier = max(m.max_frontier, len(frontier))
        node = frontier.popleft(); m.nodes_expanded += 1
        _tick(m, progress_cb)

        for child in _children(node, problem, m):
            if child.state in explored: continue
            if problem.goal_test(child.state):
                m.found=True; m.solution_depth=child.depth; m.solution_cost=child.cost
                m.stop(); return child, m
            explored.add(child.state); frontier.append(child)

    m.stop(); return None, m


# ══════════════════════════════════════════════════════════════════════════════
# 2. DFS
# ══════════════════════════════════════════════════════════════════════════════

def dfs(problem: Problem, node_limit=_DEFAULT_LIMIT, progress_cb=None,
        max_depth=1000, **_):
    """
    LIFO stack — deepest-first exploration.
    Memory efficient; solution may not be optimal.
    Time: O(b^m)   Space: O(b·m)
    """
    m = Metrics(strategy="DFS", problem_name=type(problem).__name__)
    m.start()

    frontier = [Node(problem.initial_state())]
    explored = set()

    while frontier:
        if node_limit and m.nodes_expanded >= node_limit:
            m.hit_node_limit = True; break
        m.max_frontier = max(m.max_frontier, len(frontier))
        node = frontier.pop()
        if node.state in explored: continue
        explored.add(node.state); m.nodes_expanded += 1
        _tick(m, progress_cb)

        if problem.goal_test(node.state):
            m.found=True; m.solution_depth=node.depth; m.solution_cost=node.cost
            m.stop(); return node, m

        if node.depth < max_depth:
            for child in reversed(list(_children(node, problem, m))):
                if child.state not in explored:
                    frontier.append(child)

    m.stop(); return None, m


# ══════════════════════════════════════════════════════════════════════════════
# 3. DLS
# ══════════════════════════════════════════════════════════════════════════════

def dls(problem: Problem, limit=10, node_limit=_DEFAULT_LIMIT,
        progress_cb=None, **_):
    """
    DFS with a hard depth cutoff — prevents infinite loops.
    Time: O(b^L)   Space: O(b·L)
    """
    m = Metrics(strategy=f"DLS(L={limit})", problem_name=type(problem).__name__)
    m.start()
    result = _dls_rec(Node(problem.initial_state()), problem, limit, set(), m,
                      node_limit, progress_cb)
    if isinstance(result, Node):
        m.found=True; m.solution_depth=result.depth; m.solution_cost=result.cost
    m.stop()
    return (result if isinstance(result, Node) else None), m


def _dls_rec(node, problem, limit, visited, m, cap, cb):
    if problem.goal_test(node.state): return node
    if limit == 0: return _CUTOFF
    if cap and m.nodes_expanded >= cap: m.hit_node_limit=True; return None

    visited = visited | {node.state}
    m.nodes_expanded += 1; _tick(m, cb)
    hit_cutoff = False

    for child in _children(node, problem, m):
        if child.state in visited: continue
        r = _dls_rec(child, problem, limit-1, visited, m, cap, cb)
        if r is _CUTOFF: hit_cutoff = True
        elif r is not None: return r

    return _CUTOFF if hit_cutoff else None


# ══════════════════════════════════════════════════════════════════════════════
# 4. IDDFS
# ══════════════════════════════════════════════════════════════════════════════

def iddfs(problem: Problem, max_limit=50, node_limit=_DEFAULT_LIMIT,
          progress_cb=None, **_):
    """
    DLS at limits 0,1,2,… — optimal like BFS, space-efficient like DFS.
    Best general-purpose uninformed strategy.
    Time: O(b^d)   Space: O(b·d)
    """
    m = Metrics(strategy="IDDFS", problem_name=type(problem).__name__)
    m.start()

    for depth_lim in range(max_limit+1):
        r = _dls_rec(Node(problem.initial_state()), problem, depth_lim,
                     set(), m, node_limit, progress_cb)
        if r is not _CUTOFF and r is not None:
            if isinstance(r, Node):
                m.found=True; m.solution_depth=r.depth; m.solution_cost=r.cost
            m.stop(); return (r if isinstance(r, Node) else None), m

    m.stop(); return None, m


# ══════════════════════════════════════════════════════════════════════════════
# 5. UCS
# ══════════════════════════════════════════════════════════════════════════════

def ucs(problem: Problem, node_limit=_DEFAULT_LIMIT, progress_cb=None, **_):
    """
    Min-heap by cumulative cost — optimal for any non-negative step costs.
    Equivalent to BFS for unit costs.
    Time & Space: O(b^(1+⌊C*/ε⌋))
    """
    m = Metrics(strategy="UCS", problem_name=type(problem).__name__)
    m.start()

    frontier = [(0.0, Node(problem.initial_state()))]
    explored = {}

    while frontier:
        if node_limit and m.nodes_expanded >= node_limit:
            m.hit_node_limit=True; break
        m.max_frontier = max(m.max_frontier, len(frontier))
        cost, node = heapq.heappop(frontier)
        if node.state in explored and explored[node.state] < cost: continue
        explored[node.state] = cost; m.nodes_expanded += 1
        _tick(m, progress_cb)

        if problem.goal_test(node.state):
            m.found=True; m.solution_depth=node.depth; m.solution_cost=node.cost
            m.stop(); return node, m

        for child in _children(node, problem, m):
            if child.state not in explored:
                heapq.heappush(frontier, (child.cost, child))

    m.stop(); return None, m


# ══════════════════════════════════════════════════════════════════════════════
# 6. BDS
# ══════════════════════════════════════════════════════════════════════════════

def bds(problem: Problem, node_limit=_DEFAULT_LIMIT, progress_cb=None, **_):
    """
    Two simultaneous BFS — forward from initial, backward from goal.
    Stops when frontiers meet. Falls back to BFS if unsupported.
    Time & Space: O(b^(d/2))
    """
    m = Metrics(strategy="BDS", problem_name=type(problem).__name__)
    m.start()

    if not problem.supports_bds():
        m.strategy = "BDS*"
        node, bm = bfs(problem, node_limit=node_limit)
        for a in ("found","nodes_expanded","nodes_generated","max_frontier",
                  "max_depth_seen","solution_depth","solution_cost","hit_node_limit"):
            setattr(m, a, getattr(bm, a))
        m.stop(); return node, m

    fwd_root = Node(problem.initial_state())
    bwd_root = Node(problem.goal_state())
    fwd_q = deque([fwd_root]); fwd_v = {fwd_root.state: fwd_root}
    bwd_q = deque([bwd_root]); bwd_v = {bwd_root.state: bwd_root}

    def step(q, vis, other, forward):
        if not q: return None
        node = q.popleft(); m.nodes_expanded += 1
        _tick(m, progress_cb)
        acts = (problem.actions(node.state) if forward
                else problem.reverse_actions(node.state))
        for a in acts:
            s2 = (problem.result(node.state, a) if forward
                  else problem.reverse_result(node.state, a))
            child = Node(s2, node, a, node.cost + problem.step_cost(node.state,a))
            m.nodes_generated += 1
            m.max_depth_seen = max(m.max_depth_seen, child.depth)
            if s2 not in vis:
                vis[s2] = child; q.append(child)
                m.max_frontier = max(m.max_frontier, len(q))
            if s2 in other: return s2
        return None

    while fwd_q or bwd_q:
        if node_limit and m.nodes_expanded >= node_limit:
            m.hit_node_limit=True; break
        meet = step(fwd_q, fwd_v, bwd_v, True)
        if meet:
            fn=fwd_v[meet]; bn=bwd_v[meet]
            m.found=True; m.solution_depth=fn.depth+bn.depth
            m.solution_cost=fn.cost+bn.cost; m.stop(); return fn, m
        meet = step(bwd_q, bwd_v, fwd_v, False)
        if meet:
            fn=fwd_v[meet]; bn=bwd_v[meet]
            m.found=True; m.solution_depth=fn.depth+bn.depth
            m.solution_cost=fn.cost+bn.cost; m.stop(); return fn, m

    m.stop(); return None, m


# ── registry ──────────────────────────────────────────────────────────────────

STRATEGIES = {
    "BFS"  : bfs,
    "DFS"  : dfs,
    "DLS"  : dls,
    "IDDFS": iddfs,
    "UCS"  : ucs,
    "BDS"  : bds,
}
