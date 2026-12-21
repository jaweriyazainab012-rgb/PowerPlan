"""Stack (LIFO) using a linked chain (own implementation).

Used for undo and redo: two stacks, one for undo and one for redo.
push / pop / peek = O(1).
"""


class _Node:
    def __init__(self, value, below):
        self.value = value
        self.below = below


class Stack:
    def __init__(self):
        self.top = None
        self.size = 0

    def push(self, value):
        self.top = _Node(value, self.top)
        self.size += 1

    def pop(self):
        if self.top is None:
            return None
        v = self.top.value
        self.top = self.top.below
        self.size -= 1
        return v

    def peek(self):
        return self.top.value if self.top else None

    def is_empty(self):
        return self.size == 0

    def clear(self):
        self.top = None
        self.size = 0

    def to_list(self):
        """Items from the top down."""
        out, node = [], self.top
        while node:
            out.append(node.value)
            node = node.below
        return out

    def __len__(self):
        return self.size

    def __bool__(self):
        return self.size > 0


if __name__ == "__main__":
    undo, redo = Stack(), Stack()
    for step in ["add task A", "add task B"]:
        undo.push(step)
    redo.push(undo.pop())
    print(undo.peek(), redo.peek(), len(undo), len(redo))
