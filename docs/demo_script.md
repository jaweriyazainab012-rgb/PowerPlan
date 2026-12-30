# Demo script (viva)

Run each demo once before the evaluation and read its output.

## Evaluation 1: linear structures, hashing, heaps, sorting
1. `python demo_eval1.py` and walk through the 9 sections.
2. `python main.py --fresh`, sign in as `jaweria / user123`.
3. **My day:** add a task, press Undo and Redo (two stacks). Add a low-urgency task and a high one: the high one gets the best slot (max-heap).
4. **UPS planner:** move the battery slider and show devices turning off by priority (heap).
5. **Admin, Sorting lab:** run all 7 sorts on the same data.
6. Say: passwords are salted hashes stored in our own hash table.

## Evaluation 2: trees
1. `python demo_eval2.py`.
2. Admin, **Schedules:** add an outage that overlaps another one. It is rejected by checking the two neighbours in the AVL tree.
3. Admin, **Users:** type "t" in search (BST in-order walk of names starting with t).
4. User, **Reminders** and **My Home:** entries stay in time order (red-black tree).
5. Say: a BST fed sorted keys becomes a line, the AVL tree rotates and stays shallow.

## Evaluation 3: graphs, final system
1. `python demo_eval3.py`.
2. Technician, **Fault map:** click FT, PS, JT, then Confirm. Tickets are created by severity and users are alerted with the feeder named.
3. Technician, **Repair route:** Dijkstra route to the top ticket.
4. User, **Nearest power:** Dijkstra to the closest area with power.
5. Admin, **Cable planner:** Kruskal and Prim totals agree.
6. Say: the directed graph Grid, feeder, area tells which areas lose power when a feeder fails.

## Tests
`python -m unittest discover -s tests -t . -v` checks every structure against Python's built-ins on random data.
