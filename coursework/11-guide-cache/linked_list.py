from dataclasses import dataclass


@dataclass(eq=False)
class Node:
    value: object
    prev: "Node | None" = None
    next: "Node | None" = None


class LinkedList:
    """Doubly linked list with constant-time operations on a known node."""

    def __init__(self):
        self.head = self.tail = None

    def push_front(self, value):
        node = Node(value)
        self._prepend(node)
        return node

    def push_back(self, value):
        node = Node(value, prev=self.tail)
        if self.tail:
            self.tail.next = node
        else:
            self.head = node
        self.tail = node
        return node

    def _prepend(self, node):
        node.next = self.head
        if self.head:
            self.head.prev = node
        else:
            self.tail = node
        self.head = node

    def remove(self, node):
        if node.prev:
            node.prev.next = node.next
        else:
            self.head = node.next
        if node.next:
            node.next.prev = node.prev
        else:
            self.tail = node.prev
        node.prev = node.next = None
        return node.value

    def pop_front(self):
        return self.remove(self.head) if self.head else None

    def pop_back(self):
        return self.remove(self.tail) if self.tail else None

    def move_front(self, node):
        if node is not self.head:
            self.remove(node)
            self._prepend(node)

    def values(self, reverse=False):
        node = self.tail if reverse else self.head
        while node is not None:
            yield node.value
            node = node.prev if reverse else node.next
