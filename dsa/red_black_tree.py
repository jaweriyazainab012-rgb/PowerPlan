"""Red-black tree (own implementation): a balanced BST that uses node colours instead of heights.

Used for: reminders and tasks ordered by time, and the My Home journal (ordered by day and start time).
Rules: the root is black; a red node never has a red child; every path from a node down to its
empty ends has the same number of black nodes. These rules keep the height <= 2 * log2(n + 1),
so insert / search = O(log n). Fixing a broken rule uses recolouring and rotations.
"""

RED, BLACK = True, False


class _Node:
    def __init__(self, key, value, color, nil):
        self.key = key
        self.value = value
        self.color = color
        self.left = nil
        self.right = nil
        self.parent = nil


class RedBlackTree:
    def __init__(self):
        self.nil = _Node(None, None, BLACK, None)       # one shared black "empty" node
        self.root = self.nil
        self.size = 0
        self.rotations = 0

    def _rotate_left(self, x):
        y = x.right
        x.right = y.left
        if y.left is not self.nil:
            y.left.parent = x
        y.parent = x.parent
        if x.parent is self.nil:
            self.root = y
        elif x is x.parent.left:
            x.parent.left = y
        else:
            x.parent.right = y
        y.left, x.parent = x, y
        self.rotations += 1

    def _rotate_right(self, x):
        y = x.left
        x.left = y.right
        if y.right is not self.nil:
            y.right.parent = x
        y.parent = x.parent
        if x.parent is self.nil:
            self.root = y
        elif x is x.parent.right:
            x.parent.right = y
        else:
            x.parent.left = y
        y.right, x.parent = x, y
        self.rotations += 1

    def insert(self, key, value=None):
        parent, node = self.nil, self.root
        while node is not self.nil:
            parent = node
            if key == node.key:
                node.value = value
                return
            node = node.left if key < node.key else node.right
        z = _Node(key, value, RED, self.nil)             # a new node always starts red
        z.parent = parent
        if parent is self.nil:
            self.root = z
        elif key < parent.key:
            parent.left = z
        else:
            parent.right = z
        self.size += 1
        self._fix_insert(z)

    def _fix_insert(self, z):
        while z.parent.color == RED:                     # red parent and red child: rule broken
            if z.parent is z.parent.parent.left:
                uncle = z.parent.parent.right
                if uncle.color == RED:                   # case 1: red uncle -> recolour, move up
                    z.parent.color = uncle.color = BLACK
                    z.parent.parent.color = RED
                    z = z.parent.parent
                else:
                    if z is z.parent.right:              # case 2: bend -> rotate into a straight line
                        z = z.parent
                        self._rotate_left(z)
                    z.parent.color = BLACK               # case 3: straight line -> rotate grandparent
                    z.parent.parent.color = RED
                    self._rotate_right(z.parent.parent)
            else:
                uncle = z.parent.parent.left
                if uncle.color == RED:
                    z.parent.color = uncle.color = BLACK
                    z.parent.parent.color = RED
                    z = z.parent.parent
                else:
                    if z is z.parent.left:
                        z = z.parent
                        self._rotate_right(z)
                    z.parent.color = BLACK
                    z.parent.parent.color = RED
                    self._rotate_left(z.parent.parent)
        self.root.color = BLACK

    def search(self, key, default=None):
        n = self.root
        while n is not self.nil:
            if key == n.key:
                return n.value
            n = n.left if key < n.key else n.right
        return default

    def floor(self, key):
        """(key, value) with the largest key <= given key, or None."""
        n, best = self.root, None
        while n is not self.nil:
            if n.key <= key:
                best, n = n, n.right
            else:
                n = n.left
        return (best.key, best.value) if best else None

    def ceiling(self, key, strict=False):
        """(key, value) with the smallest key >= given key (> if strict), or None."""
        n, best = self.root, None
        while n is not self.nil:
            if n.key > key or (not strict and n.key == key):
                best, n = n, n.left
            else:
                n = n.right
        return (best.key, best.value) if best else None

    def inorder(self):
        out, stack, n = [], [], self.root
        while stack or n is not self.nil:
            while n is not self.nil:
                stack.append(n)
                n = n.left
            n = stack.pop()
            out.append((n.key, n.value))
            n = n.right
        return out

    def height(self):
        def h(n):
            return 0 if n is self.nil else 1 + max(h(n.left), h(n.right))
        return h(self.root)

    def is_valid(self):
        """Check all red-black rules (used by the demo and tests)."""
        if self.root.color != BLACK:
            return False

        def check(n):                                    # returns black height, or -1 if broken
            if n is self.nil:
                return 1
            if n.color == RED and (n.left.color == RED or n.right.color == RED):
                return -1
            l, r = check(n.left), check(n.right)
            if l == -1 or r == -1 or l != r:
                return -1
            return l + (n.color == BLACK)
        return check(self.root) != -1

    def __len__(self):
        return self.size


if __name__ == "__main__":
    t = RedBlackTree()
    for hour in [14.5, 9, 16, 6, 21, 12, 18.5, 7]:
        t.insert((hour, 0), f"reminder at {hour}")
    print([k[0] for k, _ in t.inorder()], "| valid:", t.is_valid(), "| height:", t.height(), "| rotations:", t.rotations)
    print("floor 13:", t.floor((13, 9)), "| ceiling 13:", t.ceiling((13, 0), strict=True))
