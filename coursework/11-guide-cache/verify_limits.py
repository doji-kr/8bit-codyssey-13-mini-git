from main import ExpiringStore


def step(cache, command, result):
    output = cache.execute(command)
    print(f"mini-redis> {command}\n{output}")
    assert output == result, (command, output, result)


def verify():
    now = 0
    cache = ExpiringStore(lambda: now)
    step(cache, "CONFIG SET maxmemory 4", "OK")
    step(cache, "SET A 1", "OK")
    step(cache, "SET B 2", "OK")
    step(cache, "GET A", '"1"')
    step(cache, "SET C 3", "OK")
    step(cache, "INFO memory", "used_memory:4\nmaxmemory:4\nevicted_keys:1")
    step(cache, "GET B", "(nil)")
    step(cache, "GET A", '"1"')
    step(cache, "GET C", '"3"')
    step(cache, "SET C very-long", "(error) OOM command not allowed when used_memory > 'maxmemory'")
    step(cache, "GET C", '"3"')
    step(cache, "CONFIG SET maxmemory -1", "(error) ERR value is not an integer or out of range")
    step(cache, "CONFIG SET maxmemory 0", "OK")
    step(cache, "EXPIRE A 3", "(integer) 1")
    step(cache, "TTL A", "(integer) 3")
    step(cache, "TTL C", "(integer) -1")
    step(cache, "TTL B", "(integer) -2")
    now = 3
    print("Deterministic clock -> 3 seconds")
    step(cache, "GET A", "(nil)")
    step(cache, "INFO memory", "used_memory:2\nmaxmemory:0\nevicted_keys:1")
    step(cache, "EXPIRE C 2", "(integer) 1")
    step(cache, "SET C new", "OK")
    step(cache, "TTL C", "(integer) -1")
    step(cache, "EXPIRE C 3", "(integer) 1")
    step(cache, "EXPIRE C 5", "(integer) 1")
    now = 6
    print("Deterministic clock -> 6 seconds")
    step(cache, "GET C", '"new"')
    step(cache, "TTL C", "(integer) 2")
    step(cache, "EXPIRE C 0", "(integer) 1")
    step(cache, "TTL C", "(integer) -2")
    step(cache, 'SET 한 글', "OK")
    step(cache, "INFO memory", "used_memory:6\nmaxmemory:0\nevicted_keys:1")


if __name__ == "__main__":
    verify()
