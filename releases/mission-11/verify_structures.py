from hash_map import HashMap
from linked_list import LinkedList
from main import Store
from min_heap import MinHeap


def verify():
    order = LinkedList()
    for game in ("manual", "controls", "release", "making-of"):
        order.push_back(game)
    order.remove(order.head.next)
    forward, reverse = list(order.values()), list(order.values(reverse=True))
    assert forward == reverse[::-1] == ["manual", "release", "making-of"]
    print("After middle removal", forward, reverse)
    order.move_front(order.head.next)
    forward, reverse = list(order.values()), list(order.values(reverse=True))
    assert forward == reverse[::-1] == ["release", "manual", "making-of"]
    print("After moving to front", forward, reverse)

    mapping = HashMap()
    key = "dotch-1"
    suffix = 0
    while mapping.bucket_index(key) != mapping.bucket_index(f"manual-{suffix}"):
        suffix += 1
    other = f"manual-{suffix}"
    mapping.set(key, "Guide")
    mapping.set(other, "Controls")
    assert mapping.get(key) == "Guide" and mapping.get(other) == "Controls"
    print("Collision", mapping.bucket_index(key), key, mapping.get(key), other, mapping.get(other))
    assert mapping.delete(key) and mapping.get(other) == "Controls"
    for entry in (key, "shelf", "making-of"):
        mapping.set(entry, entry)
    assert len(mapping.buckets) == 8
    assert mapping.get(other) == "Controls" and all(mapping.get(k) == k for k in (key, "shelf", "making-of"))
    print("Redistributed 4 to 8 buckets", list(mapping.keys()))

    heap = MinHeap()
    for priority in (4, 2, 5, 1, 3):
        heap.push(priority, f"manual-{priority}")
    entries = [heap.pop() for _ in range(5)]
    assert [p for p, _ in entries] == [1, 2, 3, 4, 5]
    print("Minimum heap", entries)
    assert heap.pop() is None

    cache = Store()
    steps = [
        ("SET dotch-1 Manual", "OK"), ("get dotch-1", '"Manual"'),
        ("EXISTS dotch-1", "(integer) 1"), ("DBSIZE", "(integer) 1"),
        ("KEYS", '1. "dotch-1"'), ("DEL dotch-1", "(integer) 1"),
        ("GET dotch-1", "(nil)"), ("Mystery dotch-1", "(error) ERR unknown command 'Mystery'"),
        ("Keys *", "(error) ERR wrong number of arguments for 'Keys' command"),
    ]
    for command, expected in steps:
        actual = cache.execute(command)
        assert actual == expected, (command, actual)
        print(f"mini-redis> {command}\n{actual}")


if __name__ == "__main__":
    verify()
