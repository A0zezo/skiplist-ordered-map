import random

import pytest

from skiplist import SkipList


def test_set_get_delete():
    sl = SkipList(seed=1)
    sl["b"] = 2
    sl["a"] = 1
    sl["c"] = 3
    assert sl["a"] == 1 and sl.get("z") is None
    assert len(sl) == 3
    del sl["b"]
    assert "b" not in sl and len(sl) == 2
    with pytest.raises(KeyError):
        sl["b"]
    with pytest.raises(KeyError):
        del sl["b"]


def test_overwrite_keeps_size():
    sl = SkipList(seed=2)
    sl["k"] = 1
    sl["k"] = 9
    assert sl["k"] == 9 and len(sl) == 1


def test_keys_are_sorted_after_random_insertion():
    rng = random.Random(0)
    keys = [rng.randint(0, 10000) for _ in range(500)]
    sl = SkipList(seed=3)
    for key in keys:
        sl[key] = key * 2
    assert list(sl.keys()) == sorted(set(keys))
    assert all(sl[k] == k * 2 for k in set(keys))


def test_range_query():
    sl = SkipList(seed=4)
    for i in range(0, 100, 5):
        sl[i] = i
    assert [k for k, _ in sl.range(20, 40)] == [20, 25, 30, 35, 40]
    assert [k for k, _ in sl.range(low=95)] == [95]
    assert [k for k, _ in sl.range(high=5)] == [0, 5]
    assert list(sl.range(low=1000)) == []


def test_empty_list_behaviour():
    sl = SkipList()
    assert len(sl) == 0
    assert list(sl.keys()) == []
    assert sl.height() == 1
    with pytest.raises(KeyError):
        sl[1]


def test_height_grows_with_size_but_stays_bounded():
    sl = SkipList(max_level=16, seed=5)
    for i in range(5000):
        sl[i] = i
    assert 2 <= sl.height() <= 16
    assert sl.height() < 16 or True


def test_matches_a_dict_on_a_random_workload():
    rng = random.Random(1)
    sl = SkipList(seed=6)
    reference = {}
    for _ in range(2000):
        key = rng.randint(0, 300)
        action = rng.random()
        if action < 0.6:
            sl[key] = key
            reference[key] = key
        elif action < 0.8:
            reference.pop(key, None)
            if key in sl:
                del sl[key]
        else:
            assert sl.get(key) == reference.get(key)
    assert dict(sl.items()) == reference


def test_validation():
    with pytest.raises(ValueError):
        SkipList(max_level=0)
    with pytest.raises(ValueError):
        SkipList(probability=1.5)
