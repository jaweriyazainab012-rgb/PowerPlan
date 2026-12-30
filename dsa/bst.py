"""Binary search tree (own implementation).

Used for: user management (usernames) and the area directory (search by name).
Smaller keys go left, bigger keys go right, so an in-order walk gives sorted order.
insert / search / delete = O(h): O(log n) when balanced, O(n) if keys arrive already sorted
(this is why the AVL tree exists: it fixes that problem).
"""


class _Node:
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.left = None
        self.right = None


class BST:
    def __init__(self):
        self.root = None
        self.size = 0

    def insert(self, key, value=None):
        if self.root is None:
            self.root = _Node(key, value)
            self.size = 1
            return
        node = self.root
        while True:
            if key == node.key:
                node.value = value                    # same key: replace the value
                return
            side = "left" if key < node.key else "right"
            nxt = getattr(node, side)
            if nxt is None:
                setattr(node, side, _Node(key, value))
                self.size += 1
                return
            node = nxt

    def search(self, key, default=None):
        node = self.root
        while node:
            if key == node.key:
                return node.value
            node = node.left if key < node.key else node.right
        return default

    def delete(self, key):
        """Remove key. Returns True if it was there."""
        before = self.size
        self.root = self._delete(self.root, key)
        return self.size < before

    def _delete(self, node, key):
        if node is None:
            return None
        if key < node.key:
            node.left = self._delete(node.left, key)
        elif key > node.key:
            node.right = self._delete(node.right, key)
        else:
            self.size -= 1
            if node.left is None:                     # 0 or 1 child: lift the child up
                return node.right
            if node.right is None:
                return node.left
            succ = node.right                         # 2 children: copy in-order successor, then remove it
            while succ.left:
                succ = succ.left
            node.key, node.value = succ.key, succ.value
            self.size += 1                            # the recursive call below removes the copy again
            node.right = self._delete(node.right, succ.key)
        return node

    def inorder(self):
        """All (key, value) pairs in sorted order."""
        out, stack, node = [], [], self.root
        while stack or node:
            while node:
                stack.append(node)
                node = node.left
            node = stack.pop()
            out.append((node.key, node.value))
            node = node.right
        return out

    def starts_with(self, prefix):
        """All (key, value) whose key starts with prefix, sorted. Skips subtrees that cannot match."""
        lo, hi, out = prefix, prefix + "\uffff", []

        def walk(node):
            if node is None:
                return
            if lo < node.key:
                walk(node.left)
            if lo <= node.key <= hi:
                out.append((node.key, node.value))
            if node.key < hi:
                walk(node.right)
        walk(self.root)
        return out

    def min_key(self):
        node = self.root
        while node and node.left:
            node = node.left
        return node.key if node else None

    def height(self):
        def h(n):
            return 0 if n is None else 1 + max(h(n.left), h(n.right))
        return h(self.root)

    def __contains__(self, key):
        sentinel = object()
        return self.search(key, sentinel) is not sentinel

    def __len__(self):
        return self.size


if __name__ == "__main__":
    t = BST()
    for n in ["tariq", "jaweria", "admin", "zunaira", "sara", "ali"]:
        t.insert(n, n.upper())
    print([k for k, _ in t.inorder()], "| starts with 'a':", [k for k, _ in t.starts_with("a")])
    print("delete jaweria:", t.delete("jaweria"), "| size:", len(t), "| height:", t.height())
