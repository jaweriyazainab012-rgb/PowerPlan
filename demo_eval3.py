"""Evaluation 3 demo (no window needed):  python demo_eval3.py
Shows the graphs working: undirected graph, BFS/DFS, Dijkstra, Kruskal, Prim, directed power-flow graph."""
from dsa.dijkstra import dijkstra, shortest_path
from dsa.kruskal import kruskal, UnionFind
from dsa.prim import prim
from data.seed_data import AREAS, EDGES, S
from services.network import network, fault_areas, connected
from services.fault_flow import power_flow, fault_report


def title(t):
    print("\n" + "=" * 8, t, "=" * 8)


def names(codes):
    return ", ".join(AREAS[k][0] for k in codes)


g = network()
title("1. UNDIRECTED WEIGHTED GRAPH (Jaweria): the feeder network")
print(f"{len(g.order)} areas, {len(g.edges())} cables. Johar Town is joined to:", [(AREAS[v][0], f"{w} km") for v, w in g.neighbours("JT")])

title("2. BFS and DFS (Jaweria): fault map and connectivity")
print("BFS from Johar Town (nearest areas first):", g.bfs("JT"))
print("DFS from Johar Town (deepest first)      :", g.dfs("JT"))
print("network connected:", g.is_connected(), "| after removing every cable of Liberty:", connected([e for e in EDGES if "LB" not in e[:2]]))
S["reports"] = {"FT", "PS", "JT"}
print("reports from FT, PS, JT: connected groups of 3+ =", names(sorted(fault_areas())))
S["reports"] = {"FT", "GB"}
print("reports from FT, GB (not connected to each other): fault =", names(fault_areas()) or "none")

title("3. DIJKSTRA (Jaweria): nearest power and repair route")
dist, prev = dijkstra(g, "GB")
print("distance from the depot in Gulberg:", {AREAS[k][0]: round(d, 1) for k, d in sorted(dist.items(), key=lambda x: x[1])})
path, km = shortest_path(g, "GB", "PS")
print("repair route Gulberg -> PIA Society:", " -> ".join(AREAS[k][0] for k in path), f"({km:.1f} km)")

title("4. KRUSKAL with union-find (Jaweria) and PRIM (Zunaira): cable planner")
uf = UnionFind(["A", "B", "C"])
print("union-find: join A,B ->", uf.union("A", "B"), "| join A,B again (loop) ->", uf.union("A", "B"))
kc, kt = kruskal(list(AREAS), EDGES)
pc, pt = prim(g)
print(f"Kruskal: {len(kc)} cables, {kt:.1f} km | Prim: {len(pc)} cables, {pt:.1f} km | same cost: {abs(kt - pt) < 1e-9}")
print("a plain 'connect everything' network would cost", f"{sum(w for _, _, w in EDGES):.1f} km (all {len(EDGES)} cables)")

title("5. DIRECTED GRAPH (Zunaira): power flow Grid -> feeder -> area")
pf = power_flow()
print("order power travels:", pf.topological_order())
print("Feeder 2 fails, areas that lose power:", names(sorted(pf.reachable("Feeder 2"))))

title("6. FAULT -> TICKET -> ALERT (Zunaira)")
S["reports"] = {"FT", "PS", "JT"}
fr = fault_report()
print("suspected feeder:", fr["feeder"], "| areas in the fault:", names(sorted(fr["bad"])), "| all areas this feeder supplies:", names(fr["downstream"]))
