"""
compare/table.py
Comparison table, analysis summary, and ASCII bar chart.
"""
from typing import List
from engine.metrics import Metrics

COLS = [
    "Strategy","Found","Sol. Depth","Sol. Cost",
    "Expanded","Generated","Max Frontier","Max Depth","Time (ms)"
]


def _widths(rows):
    w = {c: len(c) for c in COLS}
    for row in rows:
        for c in COLS:
            w[c] = max(w[c], len(str(row.get(c,""))))
    return w


def print_table(metrics_list: List[Metrics], title: str = ""):
    if not metrics_list: return
    rows  = [m.row() for m in metrics_list]
    w     = _widths(rows)
    total = sum(w.values()) + len(COLS)*3 + 1

    if title:
        print(f"\n  ╔{'═'*total}╗")
        t = f"  {title}"
        print(f"  ║{t:<{total}}║")
        print(f"  ╚{'═'*total}╝")

    top = "  ┌─" + "─┬─".join("─"*w[c] for c in COLS) + "─┐"
    hdr = "  │ " + " │ ".join(f"{c:<{w[c]}}" for c in COLS) + " │"
    div = "  ├─" + "─┼─".join("─"*w[c] for c in COLS) + "─┤"
    bot = "  └─" + "─┴─".join("─"*w[c] for c in COLS) + "─┘"

    print(top); print(hdr); print(div)
    for row in rows:
        print("  │ " + " │ ".join(f"{str(row.get(c,'')):<{w[c]}}" for c in COLS) + " │")
    print(bot); print()


def print_analysis(metrics_list: List[Metrics]):
    solved = [m for m in metrics_list if m.found]
    print("  ── Analysis " + "─"*56)
    if not solved:
        print("  No strategy found a solution within the node limit.\n"); return

    checks = [
        ("Shallowest solution ",  min(solved, key=lambda m: m.solution_depth or 9999),
         lambda m: f"depth = {m.solution_depth}"),
        ("Lowest cost        ",   min(solved, key=lambda m: m.solution_cost  or 9999),
         lambda m: f"cost  = {int(m.solution_cost)}"),
        ("Fewest expansions  ",   min(solved, key=lambda m: m.nodes_expanded),
         lambda m: f"expanded  = {m.nodes_expanded}"),
        ("Fewest generated   ",   min(solved, key=lambda m: m.nodes_generated),
         lambda m: f"generated = {m.nodes_generated}"),
        ("Smallest frontier  ",   min(solved, key=lambda m: m.max_frontier),
         lambda m: f"max frontier = {m.max_frontier}"),
        ("Fastest wall time  ",   min(solved, key=lambda m: m.elapsed_ms),
         lambda m: f"time = {m.elapsed_ms:.3f} ms"),
    ]
    for label, m, detail in checks:
        print(f"  {label}  →  {m.strategy:<8}  ({detail(m)})")
    print()


def print_bar_chart(metrics_list: List[Metrics], metric="nodes_expanded",
                    label="Nodes Expanded", width=40):
    """ASCII bar chart comparing strategies on one metric."""
    solved = [m for m in metrics_list if m.found]
    if not solved: return
    values = [(m.strategy, getattr(m, metric, 0) or 0) for m in metrics_list]
    max_v  = max(v for _, v in values) or 1

    print(f"  ── {label} (bar chart) " + "─"*38)
    for name, v in values:
        bar_len = int((v / max_v) * width)
        bar     = "█" * bar_len + "░" * (width - bar_len)
        print(f"  {name:<7}  [{bar}]  {v}")
    print()
