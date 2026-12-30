"""AVL tree (own implementation): a BST that keeps itself balanced with rotations.

Used for: outage slots ordered by start time (Schedule manager).
After every insert / delete, each node's two sides differ in height by at most 1.
If not, a rotation fixes it. So insert / delete / search = O(log n) always.
floor / ceiling give the neighbouring slots, which is how an overlapping outage is rejected.
"""


class _Node:
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.left = None
        self.right = None
        self.height = 1


def _h(n):
    return n.height if n else 0


def _fix(n):
    n.height = 1 + max(_h(n.left), _h(n.right))


class AVLTree:
    def __init__(self):
        self.root = None
        self.size = 0
        self.rotations = 0            # counted so the demo can show the tree balancing itself

    # ---- rotations ----
    def _rot_right(self, y):
        x = y.left
        y.left, x.right = x.right, y
        _fix(y)
        _fix(x)
        self.rotations += 1
        return x

    def _rot_left(self, x):
        y = x.right
        x.right, y.left = y.left, x
        _fix(x)
        _fix(y)
        self.rotations += 1
        return y

    def _balance(self, n):
        _fix(n)
        b = _h(n.left) - _h(n.right)
        if b > 1:                                     # left side too tall
            if _h(n.left.left) < _h(n.left.right):    # left-right case: turn it into left-left first
                n.left = self._rot_left(n.left)
            return self._rot_right(n)
        if b < -1:                                    # right side too tall
            if _h(n.right.right) < _h(n.right.left):  # right-left case
                n.right = self._rot_right(n.right)
            return self._rot_left(n)
        return n

    # ---- operations ----
    def insert(self, key, value=None):
        self.root = self._insert(self.root, key, value)

    def _insert(self, n, key, value):
        if n is None:
            self.size += 1
            return _Node(key, value)
        if key < n.key:
            n.left = self._insert(n.left, key, value)
        elif key > n.key:
            n.right = self._insert(n.right, key, value)
        else:
            n.value = value
            return n
        return self._balance(n)

    def delete(self, key):
        before = self.size
        self.root = self._delete(self.root, key)
        return self.size < before

    def _delete(self, n, key):
        if n is None:
            return None
        if key < n.key:
            n.left = self._delete(n.left, key)
        elif key > n.key:
            n.right = self._delete(n.right, key)
        else:
            if n.left is None or n.right is None:
                self.size -= 1
                return n.left or n.right
            s = n.right                               # two children: use the in-order successor
            while s.left:
                s = s.left
            n.key, n.value = s.key, s.value
            n.right = self._delete(n.right, s.key)       # removing the successor is the one real deletion
        return self._balance(n)

    def search(self, key, default=None):
        n = self.root
        while n:
            if key == n.key:
                return n.value
            n = n.left if key < n.key else n.right
        return default

    def floor(self, key):
        """(key, value) with the largest key <= given key, or None."""
        n, best = self.root, None
        while n:
            if n.key <= key:
                best, n = n, n.right
            else:
                n = n.left
        return (best.key, best.value) if best else None

    def ceiling(self, key, strict=False):
        """(key, value) with the smallest key >= given key (> if strict), or None."""
        n, best = self.root, None
        while n:
            if n.key > key or (not strict and n.key == key):
                best, n = n, n.left
            else:
                n = n.right
        return (best.key, best.value) if best else None

    def inorder(self):
        out, stack, n = [], [], self.root
        while stack or n:
            while n:
                stack.append(n)
                n = n.left
            n = stack.pop()
            out.append((n.key, n.value))
            n = n.right
        return out

    def height(self):
        return _h(self.root)

    def is_balanced(self):
        """Check the AVL rule on every node (used by the demo and tests)."""
        def ok(n):
            if n is None:
                return True
            return abs(_h(n.left) - _h(n.right)) <= 1 and ok(n.left) and ok(n.right)
        return ok(self.root)

    def __len__(self):
        return self.size


if __name__ == "__main__":
    t = AVLTree()
    for start in [10, 12, 14, 16, 18, 20, 22]:        # sorted input: a plain BST would become a line
        t.insert(start, [start, start + 1])
    print("height", t.height(), "(plain BST would be 7) | rotations", t.rotations, "| balanced", t.is_balanced())
    print("floor(15):", t.floor(15), "| ceiling(15):", t.ceiling(15), "| delete 14:", t.delete(14), t.is_balanced())
