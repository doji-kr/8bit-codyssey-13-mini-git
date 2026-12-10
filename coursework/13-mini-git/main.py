"""Inspect release commit metadata in an 8bit-themed Mini Git REPL."""

import shlex
from collections import deque
from dataclasses import dataclass
from datetime import datetime, timezone
from itertools import count


@dataclass(frozen=True)
class Commit:
    key: str
    message: str
    author: str
    timestamp: datetime
    parents: tuple[str, ...]


def merge_sort(items, key):
    if len(items) < 2:
        return items
    middle = len(items) // 2
    left, right = merge_sort(items[:middle], key), merge_sort(items[middle:], key)
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    return merged + left[i:] + right[j:]


class MiniGit:
    def __init__(self):
        self.sequence = count(1)
        self.author = None
        self.branches = {}
        self.commits = {}
        self.by_keyword = {}
        self.by_author = {}
        self.neighbors = {}
        self.branch = "main"

    def initialize(self, author):
        self.author = author
        self.branch = "main"
        self.branches = {"main": None}
        self.commits.clear()
        self.by_keyword.clear()
        self.by_author.clear()
        self.neighbors.clear()
        return "Initialized main"

    def create_commit(self, message):
        parent = self.branches[self.branch]
        key = f"{next(self.sequence):08x}"
        commit = Commit(key, message, self.author, datetime.now(timezone.utc), (parent,) if parent else ())
        self.commits[key] = commit
        self.branches[self.branch] = key
        self.by_author.setdefault(self.author, []).append(key)
        for token in set(message.lower().split()):
            self.by_keyword.setdefault(token, []).append(key)
        self.neighbors[key] = list(commit.parents)
        if parent:
            self.neighbors[parent].append(key)
        return f"Committed {key}"

    def format_commits(self, keys):
        return "\n".join(
            f"{key} {self.commits[key].author} {self.commits[key].timestamp.isoformat(timespec='seconds')} {self.commits[key].message}"
            for key in keys
        ) or "No commits"

    def ancestors(self, key):
        visited = set()
        pending = list(self.commits[key].parents)
        while pending:
            parent = pending.pop()
            if parent not in visited:
                visited.add(parent)
                pending.extend(self.commits[parent].parents)
        return self.format_commits(key for key in self.commits if key in visited)

    def path(self, first, last):
        prior = {first: None}
        queue = deque([first])
        while queue:
            key = queue.popleft()
            if key == last:
                result = []
                while key is not None:
                    result.append(key)
                    key = prior[key]
                return "->".join(reversed(result))
            for adjacent in merge_sort(self.neighbors[key], key=str):
                if adjacent not in prior:
                    prior[adjacent] = key
                    queue.append(adjacent)
        return "No path"

    def execute(self, line):
        try:
            tokens = shlex.split(line)
        except ValueError:
            return "Invalid args"
        if not tokens:
            return None
        command, *args = tokens
        command = command.upper()
        expected = {"INIT": (1,), "BRANCH": (1,), "SWITCH": (1,), "COMMIT": (1,),
                    "LOG": (0, 1), "PATH": (2,), "ANCESTORS": (1,), "SEARCH": (1,)}
        if command not in expected:
            return f"Unknown command: {tokens[0]}"
        if len(args) not in expected[command] or any(not item.strip() for item in args):
            return "Invalid args"
        if command == "INIT":
            return self.initialize(args[0])
        if self.author is None:
            return "Initialize first"
        if command == "BRANCH":
            if args[0] in self.branches:
                return f"Branch exists: {args[0]}"
            self.branches[args[0]] = self.branches[self.branch]
            return f"Branch created: {args[0]}"
        if command == "SWITCH":
            if args[0] not in self.branches:
                return f"Unknown branch: {args[0]}"
            self.branch = args[0]
            return f"Switched to {self.branch}"
        if command == "COMMIT":
            return self.create_commit(args[0])
        if command == "SEARCH":
            if args[0].startswith("--author="):
                author = args[0].removeprefix("--author=")
                return self.format_commits(self.by_author.get(author, ())) if author else "Invalid args"
            if args[0].startswith("--"):
                return "Invalid args"
            return self.format_commits(self.by_keyword.get(args[0].lower(), ()))
        if command == "LOG":
            if not args:
                # A parent is created before its descendants, so insertion order is topological.
                return self.format_commits(self.commits)
            field = args[0].removeprefix("--sort-by=")
            if not args[0].startswith("--sort-by=") or field not in ("date", "author"):
                return "Invalid args"
            name = "timestamp" if field == "date" else "author"
            return self.format_commits(merge_sort(list(self.commits), key=lambda key: (getattr(self.commits[key], name), key)))
        for key in args:
            if key not in self.commits:
                return f"Unknown commit: {key}"
        return self.path(*args) if command == "PATH" else self.ancestors(args[0])


def main():
    repo = MiniGit()
    while True:
        try:
            line = input("mini-git> ")
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if line.strip().lower() in ("exit", "quit"):
            return
        if result := repo.execute(line):
            print(result)


if __name__ == "__main__":
    main()
