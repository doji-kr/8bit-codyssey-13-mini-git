"""A small interactive cache for 8bit guide excerpts."""

import json
import math
import shlex
import time
from dataclasses import dataclass

from hash_map import HashMap
from linked_list import LinkedList
from min_heap import MinHeap


def integer(value):
    return f"(integer) {int(value)}"


class Store:
    def __init__(self):
        self.data = HashMap()

    def set(self, key, value):
        self.data.set(key, value)
        return "OK"

    def get(self, key):
        return self.data.get(key)

    def delete(self, key):
        return self.data.delete(key)

    def extra(self, raw, command, args):
        return None

    def execute(self, line):
        try:
            words = shlex.split(line)
        except ValueError:
            words = line.split()
            return self.wrong_args(words[0]) if words else None
        if not words:
            return None
        raw, *args = words
        command = raw.upper()
        if command in ("SET", "GET", "DEL", "EXISTS", "DBSIZE", "KEYS"):
            expected = 2 if command == "SET" else 0 if command in ("DBSIZE", "KEYS") else 1
            if len(args) != expected:
                return self.wrong_args(raw)
            if command == "SET":
                return self.set(*args)
            if command == "GET":
                value = self.get(args[0])
                return "(nil)" if value is None else json.dumps(value, ensure_ascii=False)
            if command == "DEL":
                return integer(self.delete(args[0]))
            if command == "EXISTS":
                return integer(self.data.find(args[0]) is not None)
            if command == "DBSIZE":
                return integer(len(self.data))
            lines = [f"{i}. {json.dumps(key, ensure_ascii=False)}" for i, key in enumerate(self.data.keys(), 1)]
            return "\n".join(lines) if lines else "(empty array)"
        return self.extra(raw, command, args) or f"(error) ERR unknown command '{raw}'"

    @staticmethod
    def wrong_args(raw):
        return f"(error) ERR wrong number of arguments for '{raw}' command"


@dataclass
class CachedValue:
    key: str
    value: str
    bytes_used: int
    deadline: float | None = None
    generation: int = 0


class ExpiringStore(Store):
    """Extend the guide cache with a byte budget, LRU order, and TTL."""

    def __init__(self, clock=time.monotonic):
        super().__init__()
        self.clock = clock
        self.lru = LinkedList()
        self.expiry = MinHeap()
        self.maxmemory = self.used_memory = self.evicted_keys = 0

    def execute(self, line):
        now = self.clock()
        while self.expiry.peek() and self.expiry.peek()[0] <= now:
            _, (node, generation) = self.expiry.pop()
            item = node.value
            if self.data.get(item.key) is node and item.generation == generation:
                self.delete(item.key)
        return super().execute(line)

    def set(self, key, value):
        size = len(key.encode("utf-8")) + len(value.encode("utf-8"))
        if self.maxmemory and size > self.maxmemory:
            return "(error) OOM command not allowed when used_memory > 'maxmemory'"
        self.delete(key)
        node = self.lru.push_front(CachedValue(key, value, size))
        self.data.set(key, node)
        self.used_memory += size
        self.evict()
        return "OK"

    def get(self, key):
        node = self.data.get(key)
        if node is not None:
            self.lru.move_front(node)
            return node.value.value
        return None

    def delete(self, key):
        node = self.data.get(key)
        if node is None:
            return False
        self.used_memory -= self.lru.remove(node).bytes_used
        return self.data.delete(key)

    def evict(self):
        while self.maxmemory and self.used_memory > self.maxmemory:
            self.delete(self.lru.tail.value.key)
            self.evicted_keys += 1

    def extra(self, raw, command, args):
        if command == "CONFIG" and len(args) == 3 and args[0].upper() == "SET" and args[1].lower() == "maxmemory":
            size = self.parse_integer(args[2])
            if size is None or size < 0:
                return "(error) ERR value is not an integer or out of range"
            self.maxmemory = size
            self.evict()
            return "OK"
        if command == "INFO" and len(args) == 1 and args[0].lower() == "memory":
            return f"used_memory:{self.used_memory}\nmaxmemory:{self.maxmemory}\nevicted_keys:{self.evicted_keys}"
        if command in ("CONFIG", "INFO"):
            return self.wrong_args(raw)
        if command not in ("EXPIRE", "TTL"):
            return super().extra(raw, command, args)
        if len(args) != (2 if command == "EXPIRE" else 1):
            return self.wrong_args(raw)

        node = self.data.get(args[0])
        if command == "TTL":
            if node is None:
                return integer(-2)
            if node.value.deadline is None:
                return integer(-1)
            return integer(max(0, math.ceil(node.value.deadline - self.clock())))

        seconds = self.parse_integer(args[1])
        if seconds is None:
            return "(error) ERR value is not an integer or out of range"
        if node is None:
            return integer(0)
        if seconds <= 0:
            return integer(self.delete(args[0]))
        try:
            deadline = self.clock() + seconds
        except OverflowError:
            return "(error) ERR value is not an integer or out of range"
        node.value.deadline = deadline
        node.value.generation += 1
        self.expiry.push(deadline, (node, node.value.generation))
        return integer(1)

    @staticmethod
    def parse_integer(value):
        digits = value.lstrip("+-")
        if not digits.isascii() or not digits.isdecimal():
            return None
        try:
            return int(value)
        except ValueError:
            return None


def main():
    store = ExpiringStore()
    while True:
        try:
            line = input("mini-redis> ")
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if line.strip().lower() in ("exit", "quit"):
            return
        output = store.execute(line)
        if output is not None:
            print(output)


if __name__ == "__main__":
    main()
