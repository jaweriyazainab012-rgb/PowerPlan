# PowerPlan: A Smart Load-Shedding Assistant

Desktop app (Python + PyQt5) that plans your day around power outages.
Data Structures & Algorithms course project, UET Lahore. Instructor: Sir Nazeef Ul Haq.

> Other apps tell you when the light goes. PowerPlan tells you what to do about it.

## Run
```
pip install -r requirements.txt
python main.py            # add --fresh to ignore saved data
```
Accounts: `jaweria / user123` (User), `tariq / tech123` (Technician), `admin / admin123` (Admin)

Demos without a window (one per evaluation) and automatic tests:
```
python demo_eval1.py      # hash table, linked list, heaps, queue, stacks, 7 sorts, planner, UPS, storage
python demo_eval2.py      # BST, AVL tree, red-black tree, schedules, reminders, home journal
python demo_eval3.py      # graph, BFS/DFS, Dijkstra, Kruskal, Prim, directed power-flow graph
python -m unittest discover -s tests -t . -v
```

## Team
- **Jaweria Zainab (2025-CS-94):** hash table, linked list, max-heap and ticket heap, file storage, BST, AVL tree, undirected graph, BFS/DFS, Dijkstra, Kruskal
- **Zunaira Awais:** queue, two stacks, planning engine, all 7 sorts, red-black tree, directed graph, Prim, fault-to-ticket-to-alert flow

## Structure
| Folder | What is inside |
|---|---|
| `dsa/` | Our own data structures and algorithms (no built-in dict, heapq or sorted inside) |
| `services/` | App logic: login, planner, schedules, storage, network, reminders ... |
| `ui/` | Screens (`user/`, `technician/`, `admin/`) and shared widgets |
| `data/` | Sample data and the saved JSON files (created when you run the app) |
| `docs/` | Proposal, work division, Big-O table, demo script |
| `tests/` | Automatic tests for every structure |

Rule: screens call services, services call `dsa`. `dsa` never imports from `ui`.

## Where each structure is used
| Structure / algorithm | Where in PowerPlan |
|---|---|
| Hash table with chaining | Login with salted password hashes, user accounts |
| Linked list | Daily timeline, favourite and recent areas, activity log |
| Max-heap | Most urgent task, UPS device priority, technician tickets by severity |
| Queue | Inbox and announcements, tasks that did not fit in any window |
| Two stacks | Undo and redo of the task plan |
| BST | Search users and areas by name |
| AVL tree | Outage slots by start time (Schedule manager), rejects overlaps |
| Red-black tree | Reminders and the My Home journal ordered by time |
| Undirected weighted graph | Feeder network (areas and cables) |
| BFS / DFS | Fault map groups, network connectivity check |
| Dijkstra (min-heap) | Nearest area with power, technician repair route |
| Kruskal (union-find) and Prim | Cable planner: cheapest layout, both must agree |
| Directed graph | Power flow Grid, feeder, area: which areas lose power in a feeder fault |
| Insertion sort | Adds one task into the sorted timeline, and inside bucket sort |
| Merge sort | Analytics: areas ranked by outage hours |
| Bubble, selection, counting, radix, bucket | Sorting Lab compares all 7 sorts on the same data |

Big-O for each row: `docs/big_o_table.md`.
