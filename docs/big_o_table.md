# Big-O table

n = number of items, V = areas (vertices), E = cables (edges), k = value range, d = digits.

| Structure / algorithm | Operation | Time | Where PowerPlan uses it | Owner |
|---|---|---|---|---|
| Hash table (chaining) | put, get, remove | O(1) average, O(n) worst | Login, user accounts | Jaweria |
| Linked list | add at front or end | O(1) | Timeline, favourites, activity log | Jaweria |
| Linked list | search, remove, sorted insert | O(n) | | Jaweria |
| Max-heap / min-heap | push, pop | O(log n) | Urgent task, UPS priority, tickets | Jaweria |
| Max-heap / min-heap | peek | O(1) | | Jaweria |
| Queue | enqueue, dequeue | O(1) | Inbox, tasks that did not fit | Zunaira |
| Stack | push, pop | O(1) | Undo and redo | Zunaira |
| Bubble, selection sort | sort | O(n^2) | Sorting Lab | Zunaira |
| Insertion sort | sort | O(n^2), O(n) if nearly sorted | One task into a sorted list | Zunaira |
| Merge sort | sort | O(n log n) | Analytics ranking | Zunaira |
| Counting sort | sort | O(n + k) | Sorting Lab (urgency values) | Zunaira |
| Radix sort | sort | O(d * (n + k)) | Sorting Lab (times like 1530) | Zunaira |
| Bucket sort | sort | O(n + k) average | Sorting Lab (hours of the day) | Zunaira |
| BST | insert, search, delete | O(log n) average, O(n) worst | User and area search | Jaweria |
| AVL tree | insert, search, delete | O(log n) always | Outage slots by start time | Jaweria |
| Red-black tree | insert, search | O(log n) always | Reminders, home journal | Zunaira |
| BFS, DFS | traverse | O(V + E) | Fault groups, connectivity | Jaweria |
| Dijkstra with min-heap | shortest paths | O((V + E) log V) | Nearest power, repair route | Jaweria |
| Kruskal with union-find | spanning tree | O(E log E) | Cable planner | Jaweria |
| Prim with min-heap | spanning tree | O(E log V) | Cable planner comparison | Zunaira |
| Directed graph DFS | downstream areas | O(V + E) | Grid, feeder, area | Zunaira |

Hash table and BST have a worse worst case: all keys in one chain, or keys inserted already sorted.
That is why the AVL tree is used for outage slots, which are added in time order.
