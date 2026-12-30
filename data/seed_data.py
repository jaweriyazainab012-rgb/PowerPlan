"""Sample areas, feeder lines, outage slots and the starting app state."""

from dsa.linked_list import LinkedList
from dsa.linked_queue import LinkedQueue
from dsa.stack import Stack


AREAS = {"JT": ("Johar Town", 20, 250), "WT": ("Wapda Town", 300, 0), "MT": ("Model Town", 790, 110),
         "FT": ("Faisal Town", 440, 400), "PS": ("PIA Society", 40, 950), "GB": ("Gulberg", 1000, 520),
         "DH": ("DHA", 880, 950), "LB": ("Liberty", 450, 730)}  # x, y only draw the map (0..1000)


EDGES = [("JT", "WT", 1.6), ("WT", "MT", 1.8), ("JT", "FT", 3), ("JT", "PS", 2.5), ("FT", "PS", 2), ("FT", "MT", 3),
         ("MT", "GB", 3), ("GB", "DH", 6), ("PS", "DH", 5), ("FT", "DH", 4.5), ("PS", "LB", 3.2), ("LB", "DH", 2.8), ("FT", "LB", 2.5)]


OUT = {"JT": [[10, 12], [15, 17]], "WT": [[8, 10], [14, 15]], "MT": [[12, 14], [18, 19]], "FT": [[10, 12], [16, 17]],
       "PS": [[10, 12], [15, 17]], "GB": [[9, 11], [17, 19]], "DH": [[13, 15], [19, 21.5]], "LB": [[11, 13], [20, 22]]}  # DSA: AVL by start time


S = dict(user=None, role=None, area="JT", t=10.5, hist=[], redo=[], log=[], reports={"FT", "PS"}, sent=[],
         inbox=["Reminder: your next outage in Johar Town starts at 15:00. Charge your devices now.", "Welcome to PowerPlan."],
         tix=[["FT", 3], ["MT", 1]], live=None, fav=["JT", "MT"], areahist=[],
         rem=[dict(t=14.5, text="Charge the power bank")],
         settings=dict(auto_remind=True, alerts=True, default_area="JT"),
         tasks=[dict(n="Charge laptop", d=1, u=3, p=1), dict(n="Submit assignment", d=.5, u=3, p=1),
                dict(n="Study notes", d=2, u=2, p=0), dict(n="Iron clothes", d=1 / 3, u=1, p=1)],
         # My Home journal: d = days ago (negative), a/b = hours.  Sample week for Johar Town.
         home=[dict(d=d, a=a, b=b) for d, a, b in [(-1, 10, 12), (-1, 15, 17.25), (-1, 20, 21.5), (-2, 10, 12), (-2, 19.75, 21.25),
               (-3, 10.5, 12), (-3, 15, 17), (-3, 20, 21), (-4, 10, 12), (-4, 15, 16.5), (-5, 10, 12.75), (-5, 20.25, 21.5), (-6, 15, 17)]])


# Power supply: Grid -> feeder -> area (used by the directed power-flow graph)
FEEDER_OF = {"JT": "Feeder 1", "WT": "Feeder 1", "FT": "Feeder 2", "PS": "Feeder 2",
             "MT": "Feeder 3", "GB": "Feeder 3", "DH": "Feeder 4", "LB": "Feeder 4"}


DEVICES = [("Wi-Fi router", 15), ("Laptop", 45), ("LED bulb", 10), ("Fan", 40), ("Fridge", 120)]  # DSA: max-heap by priority


S["hist"], S["redo"] = Stack(), Stack()                       # undo / redo stacks
S["inbox"] = LinkedQueue.from_list(S["inbox"])                  # alerts wait in a queue
S["log"] = LinkedList()                                         # activity log (linked list)
S["fav"] = LinkedList.from_list(S["fav"])                       # favourite areas (linked list)
S["areahist"] = LinkedList()                                    # recently viewed areas (linked list)
