"""All 7 sorting algorithms."""




def s_bubble(a):
    a = a[:]
    for i in range(len(a)):
        for j in range(len(a) - i - 1):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
    return a


def s_selection(a):
    a = a[:]
    for i in range(len(a)):
        m = min(range(i, len(a)), key=lambda j: a[j])
        a[i], a[m] = a[m], a[i]
    return a


def s_insertion(a):
    a = a[:]
    for i in range(1, len(a)):
        k, j = a[i], i - 1
        while j >= 0 and a[j] > k:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = k
    return a


def s_merge(a):
    if len(a) < 2:
        return a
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
    c = [0] * 1000
    for x in a:
        c[x] += 1
    return [v for v, n in enumerate(c) for _ in range(n)]


def s_radix(a):
    e = 1
    while e < 1000:
        b = [[] for _ in range(10)]
        for x in a:
            b[x // e % 10].append(x)
        a = [x for q in b for x in q]
        e *= 10
    return a


def s_bucket(a):
    b = [[] for _ in range(10)]
    for x in a:
        b[x // 100].append(x)
    return [x for q in b for x in s_insertion(q)]


SORTS = [("Bubble", s_bubble), ("Selection", s_selection), ("Insertion", s_insertion), ("Merge", s_merge),
         ("Counting", s_counting), ("Radix", s_radix), ("Bucket", s_bucket)]


COMPLEXITY = {"Bubble": "O(n^2)", "Selection": "O(n^2)", "Insertion": "O(n^2), O(n) if nearly sorted", "Merge": "O(n log n)",
              "Counting": "O(n + k)", "Radix": "O(d * (n + k))", "Bucket": "O(n + k) on average"}
