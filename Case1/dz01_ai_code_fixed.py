"""Трёхпутевая быстрая сортировка с явным стеком. ДЗ 1."""

from __future__ import annotations


def _median_of_three(a: list[int]) -> int:
    first = a[0]
    mid = a[len(a) // 2]
    last = a[-1]
    if (first <= mid <= last) or (last <= mid <= first):
        return mid
    if (mid <= first <= last) or (last <= first <= mid):
        return first
    return last


def quicksort(data: list[int]) -> list[int]:
    """В среднем O(n log n), в худшем O(n²). Дополнительная память O(n)."""
    result = []
    stack = [(data, False)]
    while stack:
        part, ready = stack.pop()
        if ready or len(part) <= 1:
            result.extend(part)
            continue
        pivot = _median_of_three(part)
        smaller = [x for x in part if x < pivot]
        equal = [x for x in part if x == pivot]
        larger = [x for x in part if x > pivot]
        # LIFO: меньшие элементы попадут в ответ первыми.
        stack.extend([(larger, False), (equal, True), (smaller, False)])
    return result
