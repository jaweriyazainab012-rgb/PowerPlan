"""All 7 sorting algorithms (own implementations, no sorted() / list.sort()).

Each function takes a list of non-negative whole numbers and returns a NEW sorted list.
Counting, radix and bucket sort need whole numbers >= 0 (e.g. urgency 1-3, times like 1530, hours 0-23).
"""


def s_bubble(a):
    """Swap neighbours that are in the wrong order. O(n^2)."""
    a = a[:]
    for i in range(len(a)):
        for j in range(len(a) - i - 1):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
    return a


def s_selection(a):
    """Pick the smallest of the rest and put it next. O(n^2)."""
    a = a[:]
    for i in range(len(a)):
        m = i
        for j in range(i + 1, len(a)):
            if a[j] < a[m]:
                m = j
        a[i], a[m] = a[m], a[i]
    return a


def s_insertion(a):
    """Insert each item into the sorted part on its left. O(n^2), O(n) if nearly sorted.
    Also the way a single new task is added into an already sorted list."""
    a = a[:]
    for i in range(1, len(a)):
        k, j = a[i], i - 1
        while j >= 0 and a[j] > k:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = k
    return a


def s_merge(a):
    """Split in half, sort each half, merge. O(n log n)."""
    if len(a) < 2:
        return a[:]
    l, r = s_merge(a[:len(a) // 2]), s_merge(a[len(a) // 2:])
    o, i, j = [], 0, 0
    while i < len(l) and j < len(r):
        if l[i] <= r[j]:
            o.append(l[i])
            i += 1
        else:
            o.append(r[j])
            j += 1
    return o + l[i:] + r[j:]


def s_counting(a):
    """Count how often each value appears, then write them back in order. O(n + k)."""
    if not a:
        return []
    c = [0] * (max(a) + 1)
    for x in a:
        c[x] += 1
    return [v for v, n in enumerate(c) for _ in range(n)]


def s_radix(a):
    """Sort digit by digit (ones, tens, hundreds...). O(d * (n + k))."""
    if not a:
        return []
    e, top = 1, max(a)
    while e <= top:
        b = [[] for _ in range(10)]
        for x in a:
            b[x // e % 10].append(x)
        a = [x for q in b for x in q]
        e *= 10
    return a


def s_bucket(a):
    """Spread values into 10 buckets by range, insertion-sort each bucket. O(n + k) on average."""
    if not a:
        return []
    top = max(a) + 1
    b = [[] for _ in range(10)]
    for x in a:
        b[x * 10 // top].append(x)
    return [x for q in b for x in s_insertion(q)]


SORTS = [("Bubble", s_bubble), ("Selection", s_selection), ("Insertion", s_insertion), ("Merge", s_merge),
         ("Counting", s_counting), ("Radix", s_radix), ("Bucket", s_bucket)]
COMPLEXITY = {"Bubble": "O(n^2)", "Selection": "O(n^2)", "Insertion": "O(n^2), O(n) if nearly sorted", "Merge": "O(n log n)",
              "Counting": "O(n + k)", "Radix": "O(d * (n + k))", "Bucket": "O(n + k) on average"}


if __name__ == "__main__":
    data = [530, 12, 1530, 7, 530, 301]
    for name, fn in SORTS:
        print(name, fn(data))
