class MinHeap:
    """Binary minimum heap ordered by the priority of each pair."""

    def __init__(self):
        self.items = []

    def __len__(self):
        return len(self.items)

    def peek(self):
        return self.items[0] if self.items else None

    def push(self, priority, value):
        item = (priority, value)
        self.items.append(item)
        index = len(self.items) - 1
        while index > 0:
            parent = (index - 1) // 2
            if self.items[parent][0] <= item[0]:
                break
            self.items[index] = self.items[parent]
            index = parent
        self.items[index] = item

    def pop(self):
        if not self.items:
            return None
        first = self.items[0]
        last = self.items.pop()
        if not self.items:
            return first

        index = 0
        while index * 2 + 1 < len(self.items):
            child = index * 2 + 1
            if child + 1 < len(self.items) and self.items[child + 1][0] < self.items[child][0]:
                child += 1
            if self.items[child][0] >= last[0]:
                break
            self.items[index] = self.items[child]
            index = child
        self.items[index] = last
        return first
