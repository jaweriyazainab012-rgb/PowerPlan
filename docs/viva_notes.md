# Viva notes: what each structure is, why we used it, where the code is

Both of us must be able to explain every row. Open the file listed and read it once.

## Linear structures and hashing (Evaluation 1)
| Structure | One-line explanation | Why this one | File |
|---|---|---|---|
| Hash table with chaining | A key goes through a hash function to a bucket. Keys that land in the same bucket form a linked chain. The table doubles when 75% full. | Login must find a user in O(1) | `dsa/hash_table.py`, used in `services/auth.py` |
| Linked list | Nodes joined by pointers, with head and tail pointers | Cheap insert at the front: newest log line first, recently viewed areas | `dsa/linked_list.py` |
| Max-heap | Array tree where a parent is never smaller than its children | The most urgent task, the most important UPS device, the most severe ticket come out first in O(log n) | `dsa/heap.py` |
| Queue | First in, first out | Inbox: oldest alert is read first. Tasks that did not fit wait their turn | `dsa/linked_queue.py` |
| Two stacks | Last in, first out | Undo takes the last change back. Redo takes it forward again | `dsa/stack.py` |
| 7 sorts | Bubble, selection, insertion, merge, counting, radix, bucket | Sorting Lab compares their speed. Merge sort ranks areas in Analytics | `dsa/sorting.py` |
| Planning engine | Max-heap picks the most urgent task, it takes the first window that fits, otherwise it waits in the queue | Urgent power tasks get the best power hours | `services/planner.py` |

## Trees (Evaluation 2)
| Structure | One-line explanation | Why this one | File |
|---|---|---|---|
| BST | Smaller keys go left, bigger go right | Search names by prefix, in-order walk gives alphabetical order. Weakness: sorted input makes a line | `dsa/bst.py`, `services/directory.py` |
| AVL tree | A BST that rotates whenever one side gets 2 levels taller | Outage slots come in time order, which would ruin a plain BST. AVL stays O(log n). Neighbour check rejects overlaps | `dsa/avl_tree.py`, `services/schedules.py` |
| Red-black tree | A BST balanced with red and black colours. No red node has a red child, and every path has the same number of black nodes | Reminders and the home journal stay in time order. Neighbours tell us if an entry overlaps | `dsa/red_black_tree.py`, `services/reminders.py`, `services/home_journal.py` |

AVL versus red-black: AVL is stricter, so lookups are faster. Red-black does fewer rotations, so inserts are cheaper.

## Graphs (Evaluation 3)
| Structure | One-line explanation | Why this one | File |
|---|---|---|---|
| Undirected weighted graph | Areas are vertices, cables are edges with a length in km | The feeder network | `dsa/graph.py`, `services/network.py` |
| BFS (queue) and DFS (stack) | BFS visits nearest first, DFS goes deep first. Both O(V + E) | Group connected areas reporting no power (3 or more is a fault). Check the network is not split | `dsa/graph.py` |
| Dijkstra with min-heap | Always settle the closest unsettled area, then improve its neighbours | Nearest area with power, technician repair route | `dsa/dijkstra.py` |
| Kruskal with union-find | Sort cables by length, take each one that does not close a loop. Union-find answers "same group?" fast | Cheapest cable layout joining every area | `dsa/kruskal.py` |
| Prim with min-heap | Grow one tree from a start area, always adding the cheapest cable to a new area | Same job as Kruskal. The totals must match, and the planner shows it | `dsa/prim.py` |
| Directed graph | Arrows one way: Grid, feeder, area | If a feeder fails, DFS along the arrows lists every area that loses power | `dsa/directed_graph.py`, `services/fault_flow.py` |

## Questions he may ask
- **Hash table collision?** Both keys go in the same bucket's chain. We resize at 75% so chains stay short.
- **Why min-heap in Dijkstra?** Finding the closest unsettled area takes O(log n) instead of scanning all areas.
- **Kruskal versus Prim?** Kruskal joins many small trees by cable length. Prim grows one tree from a start. Both give the same total.
- **What if the AVL tree is not balanced?** Search degrades to O(n). Rotations after every insert and delete prevent this.
- **Why is counting sort only in the Sorting Lab?** Our tasks are few, so the heap is simpler. The lab shows where counting, radix and bucket sort win: whole numbers in a small range.
- **How do we know the code is correct?** `python -m unittest discover -s tests -t .` compares every structure with Python's built-ins on random data.
