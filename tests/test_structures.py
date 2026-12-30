"""Automatic tests for every own data structure and algorithm.
Run from the project folder:   python -m unittest discover -s tests -t . -v
Each structure is compared with Python's built-in behaviour on random data."""
import random
import unittest

from dsa.hash_table import HashTable
from dsa.linked_list import LinkedList
from dsa.heap import MaxHeap, MinHeap, TicketHeap
from dsa.linked_queue import LinkedQueue
from dsa.stack import Stack
from dsa.sorting import SORTS
from dsa.bst import BST
from dsa.avl_tree import AVLTree
from dsa.red_black_tree import RedBlackTree
from dsa.graph import Graph
from dsa.dijkstra import dijkstra, INF
from dsa.kruskal import kruskal, UnionFind
from dsa.prim import prim
from dsa.directed_graph import DirectedGraph

random.seed(2026)


class Linear(unittest.TestCase):
    def test_hash_table_matches_dict(self):
        for _ in range(100):
            t, ref = HashTable(3), {}
            for _ in range(random.randint(0, 120)):
                k = f"k{random.randint(0, 40)}"
                if random.random() < .7:
                    t[k] = ref[k] = random.random()
                else:
                    self.assertEqual(t.remove(k), ref.pop(k, None) is not None)
            self.assertEqual(sorted(t.items()), sorted(ref.items()))
            self.assertEqual(len(t), len(ref))

    def test_linked_list(self):
        ll, ref = LinkedList(), []
        for _ in range(300):
            x, op = random.randint(0, 20), random.random()
            if op < .3:
                ll.append(x); ref.append(x)
            elif op < .5:
                ll.prepend(x); ref.insert(0, x)
            elif op < .8 and x in ref:
                self.assertTrue(ll.remove(x)); ref.remove(x)
            else:
                ll.trim(15); del ref[15:]
            self.assertEqual(ll.to_list(), ref)
        srt = LinkedList()
        for x in [5, 1, 4, 1, 3]:
            srt.insert_sorted(x)
        self.assertEqual(srt.to_list(), [1, 1, 3, 4, 5])

    def test_heaps(self):
        for _ in range(100):
            items = [random.randint(0, 50) for _ in range(random.randint(0, 60))]
            mx, mn = MaxHeap(), MinHeap()
            for i, x in enumerate(items):
                mx.push(x, i); mn.push(x, i)
            self.assertEqual([items[i] for i in mx.drain()], sorted(items, reverse=True))
            self.assertEqual([items[i] for i in mn.drain()], sorted(items))

    def test_ticket_heap_order_and_ties(self):
        self.assertEqual(TicketHeap([["A", 1], ["B", 3], ["C", 3], ["D", 2]]).drain(),
                         [["B", 3], ["C", 3], ["D", 2], ["A", 1]])

    def test_queue_and_stack(self):
        q, s = LinkedQueue(), Stack()
        for i in range(5):
            q.enqueue(i); s.push(i)
        self.assertEqual([q.dequeue() for _ in range(6)], [0, 1, 2, 3, 4, None])
        self.assertEqual([s.pop() for _ in range(6)], [4, 3, 2, 1, 0, None])


class Sorting(unittest.TestCase):
    def test_all_seven_sorts(self):
        for _ in range(100):
            a = [random.randint(0, 2400) for _ in range(random.randint(0, 80))]
            for name, fn in SORTS:
                self.assertEqual(fn(a), sorted(a), name)
        self.assertEqual(len(SORTS), 7)


class Trees(unittest.TestCase):
    def test_bst_avl_rb_against_reference(self):
        for _ in range(150):
            b, a, r, ref = BST(), AVLTree(), RedBlackTree(), {}
            for _ in range(random.randint(0, 100)):
                k = random.randint(0, 50)
                if random.random() < .65:
                    for t in (b, a, r):
                        t.insert(k, k)
                    ref[k] = k
                else:
                    ok = k in ref
                    ref.pop(k, None)
                    self.assertEqual(b.delete(k), ok)
                    self.assertEqual(a.delete(k), ok)
                    r = RedBlackTree()                   # red-black tree is insert-only: rebuild
                    for x in ref:
                        r.insert(x, x)
                self.assertTrue(a.is_balanced())
                self.assertTrue(r.is_valid())
            want = sorted(ref.items())
            self.assertEqual(b.inorder(), want)
            self.assertEqual(a.inorder(), want)
            self.assertEqual(r.inorder(), want)
            self.assertEqual(len(a), len(ref))

    def test_avl_stays_shallow_on_sorted_input(self):
        a, b = AVLTree(), BST()
        for i in range(255):
            a.insert(i); b.insert(i)
        self.assertEqual(b.height(), 255)
        self.assertLessEqual(a.height(), 9)

    def test_bst_prefix_search(self):
        b = BST()
        for w in ["admin", "ali", "alice", "bob", "zed"]:
            b.insert(w)
        self.assertEqual([k for k, _ in b.starts_with("al")], ["ali", "alice"])


def random_graph(n=9, extra=8):
    v = list(range(n))
    edges = [(i, random.randint(0, i - 1), random.choice([1, 2, 3, 5, 8])) for i in range(1, n)]
    for _ in range(extra):
        a, b = random.sample(v, 2)
        if not any({a, b} == {x, y} for x, y, _ in edges):
            edges.append((a, b, random.choice([1, 2, 3, 5, 8])))
    return v, edges


class Graphs(unittest.TestCase):
    def test_dijkstra_against_floyd_warshall(self):
        for _ in range(100):
            v, edges = random_graph()
            g = Graph.from_edges(v, edges)
            d = [[INF] * len(v) for _ in v]
            for i in v:
                d[i][i] = 0
            for a, b, w in edges:
                d[a][b] = d[b][a] = min(d[a][b], w)
            for k in v:
                for i in v:
                    for j in v:
                        d[i][j] = min(d[i][j], d[i][k] + d[k][j])
            for s in v:
                self.assertEqual(dijkstra(g, s)[0], {j: d[s][j] for j in v})

    def test_kruskal_equals_prim_and_spans(self):
        for _ in range(100):
            v, edges = random_graph()
            kc, kt = kruskal(v, edges)
            pc, pt = prim(Graph.from_edges(v, edges))
            self.assertEqual(kt, pt)
            self.assertEqual(len(kc), len(v) - 1)
            self.assertEqual(len(pc), len(v) - 1)

    def test_union_find_rejects_loops(self):
        uf = UnionFind("abc")
        self.assertTrue(uf.union("a", "b"))
        self.assertTrue(uf.union("b", "c"))
        self.assertFalse(uf.union("a", "c"))

    def test_bfs_dfs_visit_everything_once(self):
        v, edges = random_graph()
        g = Graph.from_edges(v, edges)
        self.assertEqual(sorted(g.bfs(0)), v)
        self.assertEqual(sorted(g.dfs(0)), v)
        self.assertTrue(g.is_connected())
        self.assertFalse(Graph.from_edges([1, 2, 3], [(1, 2, 1)]).is_connected())

    def test_directed_graph_power_flow(self):
        g = DirectedGraph()
        for f, areas in {"F1": ["A", "B"], "F2": ["C"]}.items():
            g.add_edge("Grid", f)
            for a in areas:
                g.add_edge(f, a)
        self.assertEqual(g.reachable("F1"), {"A", "B"})
        self.assertEqual(g.reachable("Grid"), {"F1", "F2", "A", "B", "C"})
        order = g.topological_order()
        self.assertLess(order.index("Grid"), order.index("F1"))
        self.assertLess(order.index("F1"), order.index("A"))


class Invariants(unittest.TestCase):
    """The internal rules each structure must keep after any sequence of operations."""

    def test_heap_property(self):
        for cls, ok in ((MaxHeap, lambda p, c: p >= c), (MinHeap, lambda p, c: p <= c)):
            for _ in range(100):
                h = cls()
                for _ in range(random.randint(0, 80)):
                    if random.random() < .7 or not h:
                        h.push(random.randint(0, 30), None)
                    else:
                        h.pop()
                    for i in range(1, len(h.a)):
                        self.assertTrue(ok(h.a[(i - 1) // 2][0], h.a[i][0]))

    def test_linked_list_pointers(self):
        ll = LinkedList()
        for _ in range(500):
            op = random.random()
            if op < .4:
                ll.append(1)
            elif op < .6:
                ll.prepend(2)
            elif op < .8:
                ll.remove(random.choice([1, 2]))
            else:
                ll.trim(random.randint(0, 10))
            nodes, n = [], ll.head
            while n:
                nodes.append(n)
                n = n.next
            self.assertEqual(len(nodes), len(ll))
            self.assertIs(ll.tail, nodes[-1] if nodes else None)
            self.assertTrue(not nodes or nodes[-1].next is None)

    def test_hash_table_internals(self):
        t = HashTable(3)
        for i in range(500):
            t[f"user{i}"] = i
        self.assertLessEqual(t.count, 0.75 * t.size + 1)           # resized, chains stay short
        self.assertEqual(sum(t.chain_lengths()), t.count)
        for b, head in enumerate(t.buckets):
            n = head
            while n:
                self.assertEqual(t._hash(n.key), b)                # every key sits in its own bucket
                n = n.next
        self.assertLessEqual(max(t.chain_lengths()), 12)

    def test_queue_stack_sizes(self):
        q, s = LinkedQueue(), Stack()
        for _ in range(300):
            if random.random() < .6:
                q.enqueue(1); s.push(1)
            else:
                q.dequeue(); s.pop()
            self.assertEqual(len(q), len(q.to_list()))
            self.assertEqual(len(s), len(s.to_list()))

    def test_graph_symmetry_and_triangle_inequality(self):
        v, edges = random_graph()
        g = Graph.from_edges(v, edges)
        for a in v:
            for b, w in g.adj[a]:
                self.assertIn((a, w), list(g.adj[b]))
        d = dijkstra(g, 0)[0]
        for a, b, w in edges:
            self.assertLessEqual(d[b], d[a] + w)
            self.assertLessEqual(d[a], d[b] + w)


class AppLogic(unittest.TestCase):
    def test_slot_overlap_rules(self):
        from data.seed_data import OUT
        from services.schedules import add_slot, delete_slot
        before = [list(s) for s in OUT["JT"]]
        self.assertFalse(add_slot("JT", 11, 13))          # overlaps 10-12
        self.assertTrue(add_slot("JT", 13, 14))
        self.assertEqual(OUT["JT"], sorted(OUT["JT"]))    # kept in start-time order
        delete_slot("JT", 13)
        self.assertEqual(OUT["JT"], before)

    def test_ups_keeps_highest_priority_first(self):
        from services.ups import plan_ups
        rows = plan_ups(200, 2)
        self.assertEqual(rows[0][0], "Wi-Fi router")
        self.assertTrue(rows[0][2])
        total = sum(w for _, w, keep, _ in rows if keep)
        self.assertLessEqual(total * 2, 200)

    def test_planner_puts_urgent_task_first(self):
        from services.planner import make_plan
        tasks = [dict(n="low", d=1, u=1, p=1), dict(n="high", d=1, u=3, p=1)]
        plan, waiting = make_plan("JT", tasks)
        self.assertEqual(plan[0][2]["n"], "high")
        self.assertEqual(waiting, [])


if __name__ == "__main__":
    unittest.main()
