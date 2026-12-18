"""All 7 sorting algorithms used in PowerPlan (written by hand, no sorted()).

Every function returns a NEW sorted list and leaves the input untouched.
`key` is a function that gives the value to sort by (default: the item itself).
`reverse=True` sorts from big to small.

Where each sort is used in the app:
    counting_sort   tasks grouped by urgency (values 1, 2, 3)
    bucket_sort     tasks grouped by hour of the day (24 buckets)
    radix_sort      times written as numbers, like 1530
    merge_sort      ranking areas by outage hours (analytics)
    insertion_sort  adding one new task into an already sorted list
    bubble_sort     \
    selection_sort  /  only for the Sorting Lab comparison screen
"""

import time


def _identity(x):
    return x


# ---------------------------------------------------------------------------
# 1. Counting sort - O(n + k), integer keys in a small range (urgency 1..3)
# ---------------------------------------------------------------------------
def counting_sort(items, key=None, reverse=False):
    key = key or _identity
    n = len(items)
    if n == 0:
        return []
    keys = [key(x) for x in items]
    lo, hi = min(keys), max(keys)
    size = hi - lo + 1

    # step 1: count how many times each key appears
    count = [0] * size
    for k in keys:
        count[k - lo] += 1

    # step 2: turn counts into starting positions
    start = [0] * size
    running = 0
    order = range(size - 1, -1, -1) if reverse else range(size)
    for i in order:
        start[i] = running
        running += count[i]

    # step 3: place each item (going left to right keeps it stable)
    out = [None] * n
    for item, k in zip(items, keys):
        out[start[k - lo]] = item
        start[k - lo] += 1
    return out


# ---------------------------------------------------------------------------
# 2. Bucket sort - O(n + k) on spread-out data (hour of the day: 24 buckets)
# ---------------------------------------------------------------------------
def bucket_sort(items, key=None, bucket_count=24, reverse=False):
    key = key or _identity
    n = len(items)
    if n == 0:
        return []
    keys = [key(x) for x in items]
    lo, hi = min(keys), max(keys)
    span = hi - lo + 1

    # step 1: drop every item into its bucket
    buckets = [[] for _ in range(bucket_count)]
    for item, k in zip(items, keys):
        index = (k - lo) * bucket_count // span
        buckets[index].append(item)

    # step 2: sort each (small) bucket with insertion sort
    out = []
    for b in buckets:
        out.extend(insertion_sort(b, key=key))

    # step 3: buckets are in increasing order already
    if reverse:
        out = _reversed_stable(out, key)
    return out


def _reversed_stable(sorted_items, key):
    """Reverse a sorted list but keep equal keys in their original order."""
    out = []
    i = len(sorted_items)
    while i > 0:
        j = i
        k = key(sorted_items[i - 1])
        while j > 0 and key(sorted_items[j - 1]) == k:
            j -= 1
        out.extend(sorted_items[j:i])
        i = j
    return out


# ---------------------------------------------------------------------------
# 3. Radix sort (LSD, base 10) - times as numbers, e.g. 1530 for 15:30
# ---------------------------------------------------------------------------
def radix_sort(items, key=None, reverse=False):
    key = key or _identity
    if len(items) == 0:
        return []
    keys = [key(x) for x in items]
    if min(keys) < 0:
        raise ValueError("radix_sort works on non-negative integers only")

    out = list(items)
    biggest = max(keys)
    place = 1
    while biggest // place > 0:
        # stable counting sort on ONE digit
        count = [0] * 10
        for x in out:
            count[(key(x) // place) % 10] += 1
        for d in range(1, 10):
            count[d] += count[d - 1]
        tmp = [None] * len(out)
        for x in reversed(out):
            d = (key(x) // place) % 10
            count[d] -= 1
            tmp[count[d]] = x
        out = tmp
        place *= 10
    if reverse:
        out = _reversed_stable(out, key)
    return out


# ---------------------------------------------------------------------------
# 4. Merge sort - O(n log n), always; used for ranking areas
# ---------------------------------------------------------------------------
def merge_sort(items, key=None, reverse=False):
    key = key or _identity
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left = merge_sort(items[:mid], key, reverse)
    right = merge_sort(items[mid:], key, reverse)

    out = []
    i = j = 0
    while i < len(left) and j < len(right):
        a, b = key(left[i]), key(right[j])
        take_left = (a >= b) if reverse else (a <= b)   # <= keeps it stable
        if take_left:
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
    out.extend(left[i:])
    out.extend(right[j:])
    return out


# ---------------------------------------------------------------------------
# 5. Insertion sort - great for a list that is already almost sorted
# ---------------------------------------------------------------------------
def insertion_sort(items, key=None, reverse=False):
    key = key or _identity
    out = list(items)
    for i in range(1, len(out)):
        current = out[i]
        k = key(current)
        j = i - 1
        while j >= 0 and ((key(out[j]) < k) if reverse else (key(out[j]) > k)):
            out[j + 1] = out[j]          # shift bigger items to the right
            j -= 1
        out[j + 1] = current
    return out


def insert_sorted(sorted_items, new_item, key=None, reverse=False):
    """Insert ONE new item into an already sorted list (one insertion step).
    Returns a new list. Used when the user adds a single task."""
    key = key or _identity
    k = key(new_item)
    out = list(sorted_items) + [None]
    j = len(sorted_items) - 1
    while j >= 0 and ((key(out[j]) < k) if reverse else (key(out[j]) > k)):
        out[j + 1] = out[j]
        j -= 1
    out[j + 1] = new_item
    return out


# ---------------------------------------------------------------------------
# 6. Bubble sort - O(n^2), only for the comparison screen
# ---------------------------------------------------------------------------
def bubble_sort(items, key=None, reverse=False):
    key = key or _identity
    out = list(items)
    n = len(out)
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            a, b = key(out[j]), key(out[j + 1])
            if (a < b) if reverse else (a > b):
                out[j], out[j + 1] = out[j + 1], out[j]
                swapped = True
        if not swapped:                  # already sorted -> stop early
            break
    return out


# ---------------------------------------------------------------------------
# 7. Selection sort - O(n^2), only for the comparison screen
# ---------------------------------------------------------------------------
def selection_sort(items, key=None, reverse=False):
    key = key or _identity
    out = list(items)
    n = len(out)
    for i in range(n - 1):
        best = i
        for j in range(i + 1, n):
            a, b = key(out[j]), key(out[best])
            if (a > b) if reverse else (a < b):
                best = j
        if best != i:
            out[i], out[best] = out[best], out[i]
    return out


# ---------------------------------------------------------------------------
# Sorting Lab helper: run all 7 on the SAME data and time them
# ---------------------------------------------------------------------------
ALGORITHMS = [
    ("Bubble Sort", bubble_sort, "O(n^2)"),
    ("Selection Sort", selection_sort, "O(n^2)"),
    ("Insertion Sort", insertion_sort, "O(n^2)"),
    ("Merge Sort", merge_sort, "O(n log n)"),
    ("Counting Sort", counting_sort, "O(n + k)"),
    ("Radix Sort", radix_sort, "O(d * n)"),
    ("Bucket Sort", bucket_sort, "O(n + k)"),
]


def is_sorted(items, reverse=False):
    for i in range(len(items) - 1):
        if (items[i] < items[i + 1]) if reverse else (items[i] > items[i + 1]):
            return False
    return True


def benchmark(numbers, reverse=False):
    """Run all 7 sorts on the same list of non-negative integers.

    Returns a list of dicts, one per algorithm, in the order above:
        {"name", "complexity", "ms", "correct", "result"}
    `ms` is the time taken in milliseconds.
    """
    results = []
    for name, func, complexity in ALGORITHMS:
        data = list(numbers)                 # same input for everybody
        t0 = time.perf_counter()
        out = func(data, reverse=reverse)
        elapsed = (time.perf_counter() - t0) * 1000
        results.append({
            "name": name,
            "complexity": complexity,
            "ms": round(elapsed, 4),
            "correct": is_sorted(out, reverse) and len(out) == len(numbers),
            "result": out,
        })
    return results