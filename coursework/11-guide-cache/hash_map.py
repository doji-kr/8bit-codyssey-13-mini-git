from dataclasses import dataclass


@dataclass
class Entry:
    key: str
    value: object
    next: "Entry | None" = None


class HashMap:
    """Separate chaining with redistribution at a load factor above 0.75."""

    def __init__(self):
        self.buckets = [None] * 4
        self.size = 0

    def bucket_index(self, key):
        # Mix each UTF-8 byte into a fixed-width accumulator (FNV-1a).
        result = 2166136261
        for byte in key.encode("utf-8"):
            result = ((result ^ byte) * 16777619) & 0xFFFFFFFF
        return result % len(self.buckets)

    def find(self, key):
        entry = self.buckets[self.bucket_index(key)]
        while entry is not None:
            if entry.key == key:
                return entry
            entry = entry.next
        return None

    def get(self, key):
        entry = self.find(key)
        return entry.value if entry else None

    def set(self, key, value):
        entry = self.find(key)
        if entry:
            entry.value = value
            return
        index = self.bucket_index(key)
        self.buckets[index] = Entry(key, value, self.buckets[index])
        self.size += 1
        if self.size * 4 > len(self.buckets) * 3:
            old_entries = list(self.entries())
            self.buckets = [None] * (len(self.buckets) * 2)
            for node in old_entries:
                index = self.bucket_index(node.key)
                node.next = self.buckets[index]
                self.buckets[index] = node

    def delete(self, key):
        index = self.bucket_index(key)
        node = self.buckets[index]
        previous = None
        while node:
            if node.key == key:
                if previous:
                    previous.next = node.next
                else:
                    self.buckets[index] = node.next
                self.size -= 1
                return True
            previous, node = node, node.next
        return False

    def entries(self):
        for index in range(len(self.buckets)):
            node = self.buckets[index]
            while node:
                yield node
                node = node.next

    def keys(self):
        return (entry.key for entry in self.entries())

    def __len__(self):
        return self.size
