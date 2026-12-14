"""A skip list: an ordered map with expected O(log n) search, insert and delete.

Nodes carry a random tower height. Searching walks right until the next key is too
large, then drops a level, which skips most of the list without any rebalancing.
"""
from __future__ import annotations

import random


class _Node:
    __slots__ = ("key", "value", "forward")

    def __init__(self, key, value, height):
        self.key = key
        self.value = value
        self.forward = [None] * height


class SkipList:
    def __init__(self, max_level: int = 16, probability: float = 0.5, seed: int | None = 0):
        if max_level < 1:
            raise ValueError("max_level must be at least 1")
        if not 0.0 < probability < 1.0:
            raise ValueError("probability must be between 0 and 1")
        self.max_level = max_level
        self.probability = probability
        self.rng = random.Random(seed)
        self.head = _Node(None, None, max_level)
        self.level = 1
        self.size = 0

    def _random_level(self) -> int:
        level = 1
        while level < self.max_level and self.rng.random() < self.probability:
            level += 1
        return level

    # ---------- map interface ----------
    def __setitem__(self, key, value):
        update = [None] * self.max_level
        node = self.head
        for level in range(self.level - 1, -1, -1):
            while node.forward[level] is not None and node.forward[level].key < key:
                node = node.forward[level]
            update[level] = node
        candidate = node.forward[0]
        if candidate is not None and candidate.key == key:
            candidate.value = value
            return
        height = self._random_level()
        if height > self.level:
            for level in range(self.level, height):
                update[level] = self.head
            self.level = height
        new_node = _Node(key, value, height)
        for level in range(height):
            new_node.forward[level] = update[level].forward[level]
            update[level].forward[level] = new_node
        self.size += 1

    def __getitem__(self, key):
        node = self.head
        for level in range(self.level - 1, -1, -1):
            while node.forward[level] is not None and node.forward[level].key < key:
                node = node.forward[level]
        node = node.forward[0]
        if node is None or node.key != key:
            raise KeyError(key)
        return node.value

    def get(self, key, default=None):
        try:
            return self[key]
        except KeyError:
            return default

    def __contains__(self, key) -> bool:
        try:
            self[key]
        except KeyError:
            return False
        return True

    def __delitem__(self, key):
        update = [None] * self.max_level
        node = self.head
        for level in range(self.level - 1, -1, -1):
            while node.forward[level] is not None and node.forward[level].key < key:
                node = node.forward[level]
            update[level] = node
        target = node.forward[0]
        if target is None or target.key != key:
            raise KeyError(key)
        for level in range(self.level):
            if update[level].forward[level] is not target:
                break
            update[level].forward[level] = target.forward[level]
        while self.level > 1 and self.head.forward[self.level - 1] is None:
            self.level -= 1
        self.size -= 1

    def __len__(self):
        return self.size

    # ---------- ordering ----------
    def keys(self):
        node = self.head.forward[0]
        while node is not None:
            yield node.key
            node = node.forward[0]

    def items(self):
        node = self.head.forward[0]
        while node is not None:
            yield node.key, node.value
            node = node.forward[0]

    def range(self, low=None, high=None):
        """Items with low <= key <= high, in order."""
        node = self.head
        if low is not None:
            for level in range(self.level - 1, -1, -1):
                while node.forward[level] is not None and node.forward[level].key < low:
                    node = node.forward[level]
            node = node.forward[0]
        else:
            node = self.head.forward[0]
        while node is not None:
            if high is not None and node.key > high:
                return
            yield node.key, node.value
            node = node.forward[0]

    def height(self) -> int:
        return self.level

    def __repr__(self):
        return f"SkipList(size={self.size}, level={self.level})"
