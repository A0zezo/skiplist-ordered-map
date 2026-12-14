"""Search cost, height distribution and range queries against sorted-list and dict baselines."""
import bisect
import random
import time

from skiplist import SkipList

rng = random.Random(0)
keys = list(range(0, 200000, 2))
rng.shuffle(keys)

t0 = time.perf_counter()
sl = SkipList(seed=1)
for key in keys:
    sl[key] = key
build_ms = (time.perf_counter() - t0) * 1000
print(f"{len(keys)} insertions: {build_ms:.0f} ms, size {len(sl)}, height {sl.height()}")

print()
print("level occupancy tells you the randomisation is doing its job")
node = sl.head.forward[0]
towers = {}
while node is not None:
    towers[len(node.forward)] = towers.get(len(node.forward), 0) + 1
    node = node.forward[0]
for height in sorted(towers, reverse=True):
    print(f"  level {height:>2}: {towers[height]:>6} nodes")

print()
lookups = [rng.randrange(0, 200000) for _ in range(20000)]
t0 = time.perf_counter()
for key in lookups:
    sl.get(key)
skip_us = (time.perf_counter() - t0) / len(lookups) * 1e6

sorted_keys = sorted(sl.keys())
t0 = time.perf_counter()
for key in lookups:
    position = bisect.bisect_left(sorted_keys, key)
    found = position < len(sorted_keys) and sorted_keys[position] == key
list_us = (time.perf_counter() - t0) / len(lookups) * 1e6

dictionary = dict(sl.items())
t0 = time.perf_counter()
for key in lookups:
    dictionary.get(key)
dict_us = (time.perf_counter() - t0) / len(lookups) * 1e6

print(f"20,000 point lookups: skip list {skip_us:.2f} us, sorted list + bisect {list_us:.2f} us, "
      f"dict {dict_us:.3f} us")

t0 = time.perf_counter()
total = sum(1 for _ in sl.range(50000, 60000))
range_us = (time.perf_counter() - t0) * 1e6
print(f"range(50000, 60000) returned {total} items in {range_us:.0f} us")
print(f"tower heights seen: {sorted(towers, reverse=True)}")
