"""A small interactive cache for 8bit guide excerpts."""

import json
import shlex

from hash_map import HashMap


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


def main():
    store = Store()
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
