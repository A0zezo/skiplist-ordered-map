# skiplist-ordered-map

A skip list: an ordered map with expected O(log n) search, insert and delete, built from a linked
list of random-height towers instead of a balanced tree. The demo measures lookup cost against a
sorted list with bisect and against a dict, and shows the tower distribution.

## Layout

```
skiplist/skip.py     SkipList with set/get/delete, range queries, random tower heights
tests/test_skip.py   8 tests: ordering after random insertion, range queries, a random workload against a dict
demo.py             the runs whose output is below
```

## Run it

```
pip install -r requirements.txt
python demo.py
python -m pytest -q
```

## Real output

`python demo.py`:

```
100000 insertions: 401 ms, size 100000, height 16

level occupancy tells you the randomisation is doing its job
  level 16:      2 nodes
  level 15:      2 nodes
  level 14:      6 nodes
  level 13:     14 nodes
  level 12:     26 nodes
  level 11:     45 nodes
  level 10:     97 nodes
  level  9:    186 nodes
  level  8:    376 nodes
  level  7:    761 nodes
  level  6:   1556 nodes
  level  5:   3056 nodes
  level  4:   6337 nodes
  level  3:  12466 nodes
  level  2:  25242 nodes
  level  1:  49828 nodes

20,000 point lookups: skip list 2.55 us, sorted list + bisect 0.44 us, dict 0.090 us
range(50000, 60000) returned 5001 items in 859 us
tower heights seen: [16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1]
```

`python -m pytest -q`:

```
8 passed in 0.02s
```

## What the numbers say

- 100,000 insertions take 411 ms and produce a list 16 levels tall, which is what p=0.5 predicts for
  that size.
- The tower distribution halves as you go up: 49,828 nodes at level 1, 25,242 at level 2, 12,466 at
  level 3, down to 2 nodes at level 16.
- Point lookups cost 2.55 us on the skip list, 0.44 us on a sorted list with bisect, and 0.090 us on
  a dict. Pure Python towers are the reason: each level is an attribute access and a comparison.
- A range query over 5,000 of the 100,000 keys takes 859 us, which is where a skip list earns its
  place: the ordered structure is already there.

## Limits

- No concurrency, no lock-free variant, no snapshots. Those are the reasons real systems use skip
  lists, and none of them are here.
- Comparisons are Python `<` on keys, so keys must be mutually comparable.
- The `probability` and `max_level` knobs are exposed but untuned; memory is one list per node, which
  costs far more than an array-backed structure in Python.
- Range queries are generators walking the base level, so they are linear in the number of returned
  items plus the walk to the start.
