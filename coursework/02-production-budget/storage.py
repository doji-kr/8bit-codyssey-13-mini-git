"""Stream date-ordered rows and atomically replace each persistent file."""

import json
import os
from contextlib import contextmanager
from dataclasses import asdict
from heapq import merge
from pathlib import Path
from tempfile import NamedTemporaryFile

from models import Transaction


@contextmanager
def atomic_writer(path):
    handle = NamedTemporaryFile(mode="w", encoding="utf-8", newline="", dir=path.parent, delete=False)
    temporary = Path(handle.name)
    try:
        with handle:
            yield handle
            handle.flush()
            os.fsync(handle.fileno())
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


class Repository:
    def __init__(self, root):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def locked(self):
        # A process lock protects read/modify/write across concurrent CLI commands.
        with (self.root / ".lock").open("a+b") as lock:
            if os.name == "nt":
                import msvcrt

                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
            else:
                import fcntl

                fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            yield

    def read(self, name):
        file = self.root / f"{name}.jsonl"
        if not file.exists():
            return
        with file.open(encoding="utf-8") as source:
            for row in source:
                if row.strip():
                    yield json.loads(row)

    def write(self, name, rows):
        with atomic_writer(self.root / f"{name}.jsonl") as target:
            for row in rows:
                target.write(json.dumps(row, ensure_ascii=False) + "\n")

    def categories(self):
        return set(self.read("categories"))

    def transactions(self):
        return (Transaction(**row) for row in self.read("transactions"))

    def replace_transactions(self, added=(), removed=None):
        from operator import attrgetter

        older = (row for row in self.transactions() if row.id != removed)
        newer = sorted(added, key=attrgetter("date"), reverse=True)
        self.write("transactions", (asdict(row) for row in merge(newer, older, key=attrgetter("date"), reverse=True)))

    def budgets(self):
        return {row["month"]: row["amount"] for row in self.read("budgets")}

    def initialize(self):
        for name, defaults in (
            ("categories", ("assets", "cloud", "tools", "sales")),
            ("transactions", ()),
            ("budgets", ()),
        ):
            if not (self.root / f"{name}.jsonl").exists():
                self.write(name, defaults)
