import ast
import inspect
import itertools
import random
import sys

import pytest

from task1 import bubble_sort
from task2 import shaker_sort
from task3 import insertion_sort
from task4 import selection_sort
from task5 import shell_sort
from task6 import gnome_sort
from task8 import binary_insertion_sort
from task9 import quick_sort
import task9


SORTS = (
    bubble_sort, shaker_sort, insertion_sort, selection_sort,
    shell_sort, gnome_sort, binary_insertion_sort, quick_sort,
)
STABLE_SORTS = (
    bubble_sort, shaker_sort, insertion_sort, gnome_sort, binary_insertion_sort,
)


def check_sort(sort_func, original):
    nums = list(original)
    expected = sorted(nums)
    alias = nums
    result = sort_func(nums)
    assert result is alias
    assert nums == expected


@pytest.mark.parametrize("sort_func", SORTS, ids=lambda func: func.__name__)
@pytest.mark.parametrize("nums", [
    [], [0], [-1], [1, 0], [0, 1], [1, 1], [2, 1, 0],
    [0, 0, 0, 0], [-5, -1, -3, -5, 0, 2],
    [-(2 ** 1000), 2 ** 1000, 0, -1, 1, -(2 ** 1000)],
    [10 ** 6000, -(10 ** 6000), 0, 10 ** 5999],
    list(range(257)), list(range(256, -1, -1)),
    [1] * 257, [1, 0] * 128,
    list(range(128)) + list(range(128, -1, -1)),
    [j % 7 for j in range(257)],
    [j if j % 2 else -j for j in range(257)],
], ids=lambda nums: f"n={len(nums)}")
def test_edge_cases(sort_func, nums):
    check_sort(sort_func, nums)


@pytest.mark.parametrize("sort_func", SORTS, ids=lambda func: func.__name__)
def test_all_short_arrays_with_repetitions(sort_func):
    # Полный перебор длин 0..7: 3280 массивов на каждый алгоритм.
    for size in range(8):
        for nums in itertools.product((-1, 0, 1), repeat=size):
            check_sort(sort_func, nums)


@pytest.mark.parametrize("sort_func", SORTS, ids=lambda func: func.__name__)
def test_all_permutations(sort_func):
    for size in range(8):
        for nums in itertools.permutations(range(size)):
            check_sort(sort_func, nums)


@pytest.mark.parametrize("sort_func", SORTS, ids=lambda func: func.__name__)
def test_random_arrays(sort_func):
    rng = random.Random(20261202)
    for attempt in range(150):
        size = rng.randrange(301)
        bound = 3 if attempt % 2 else 10 ** 100
        nums = [rng.randint(-bound, bound) for _ in range(size)]
        check_sort(sort_func, nums)


class TaggedInt(int):
    def __new__(cls, value, tag):
        obj = super().__new__(cls, value)
        obj.tag = tag
        return obj


@pytest.mark.parametrize("sort_func", STABLE_SORTS, ids=lambda func: func.__name__)
def test_equal_elements_keep_their_order(sort_func):
    nums = [TaggedInt(value, i) for i, value in enumerate([2, 1, 2, 0, 1] * 20)]
    expected_tags = [value.tag for value in sorted(nums)]
    sort_func(nums)
    assert [value.tag for value in nums] == expected_tags


@pytest.mark.parametrize("sort_func", SORTS, ids=lambda func: func.__name__)
def test_no_builtin_sort_in_algorithm(sort_func):
    tree = ast.parse(inspect.getsource(sort_func))
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            assert not (isinstance(node.func, ast.Name) and node.func.id == "sorted")
            assert not (isinstance(node.func, ast.Attribute) and node.func.attr == "sort")


def test_gnome_has_exactly_one_loop():
    tree = ast.parse(inspect.getsource(gnome_sort))
    loops = [node for node in ast.walk(tree) if isinstance(node, (ast.For, ast.While))]
    assert len(loops) == 1
    assert not any(isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp,
                                  ast.GeneratorExp, ast.List, ast.Dict, ast.Set))
                   for node in ast.walk(tree))
    assert not any(isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                   and node.func.id == "gnome_sort" for node in ast.walk(tree))


class AdjacentInt(int):
    comparisons = []

    def __le__(self, other):
        self.comparisons.append((self, other))
        return int(self) <= int(other)


class AdjacentList(list):
    def __init__(self, nums):
        super().__init__(AdjacentInt(num) for num in nums)
        self.pending_write = None
        self.swaps = 0

    def __getitem__(self, index):
        assert isinstance(index, int), "Срезы требуют дополнительной памяти."
        return super().__getitem__(index)

    def __setitem__(self, index, value):
        assert isinstance(index, int)
        if self.pending_write is None:
            # Сосед, от которого пришло значение, должен быть рядом.
            other_index = next(i for i, item in enumerate(self) if item is value)
            assert abs(index - other_index) == 1
            old_value = super().__getitem__(index)
            self.pending_write = (other_index, old_value)
        else:
            other_index, old_value = self.pending_write
            assert index == other_index
            assert value is old_value
            self.pending_write = None
            self.swaps += 1
        super().__setitem__(index, value)


def test_gnome_uses_only_adjacent_comparisons_and_swaps():
    nums = AdjacentList([4, -1, 4, 0, -3, 2])
    AdjacentInt.comparisons = []

    # Во время каждого сравнения восстанавливаем текущие позиции объектов.
    original_le = AdjacentInt.__le__

    def checked_le(a, b):
        positions = {id(value): i for i, value in enumerate(nums)}
        assert abs(positions[id(a)] - positions[id(b)]) == 1
        return original_le(a, b)

    AdjacentInt.__le__ = checked_le
    try:
        assert gnome_sort(nums) is nums
    finally:
        AdjacentInt.__le__ = original_le
    assert nums == [-3, -1, 0, 2, 4, 4]
    assert nums.pending_write is None
    assert nums.swaps > 0


@pytest.mark.parametrize("pivot_side", ["left", "right"])
@pytest.mark.parametrize("pattern", ["sorted", "reversed", "equal"])
def test_quick_sort_with_bad_pivots(monkeypatch, pivot_side, pattern):
    pivot = (lambda first, last: first) if pivot_side == "left" else (
        lambda first, last: last - 1
    )
    monkeypatch.setattr(task9, "randrange", pivot)
    if pattern == "equal":
        nums = [0] * 300
    elif pattern == "sorted":
        nums = list(range(300))
    else:
        nums = list(range(300, 0, -1))
    check_sort(quick_sort, nums)


def test_quick_sort_stack_is_logarithmic():
    rng = random.Random(42)
    nums = [rng.randrange(100) for _ in range(10_000)]
    max_depth = 0
    previous_profiler = sys.getprofile()

    def profiler(frame, event, arg):
        nonlocal max_depth
        if frame.f_code is quick_sort.__code__:
            stack = frame.f_locals.get("stack", [])
            max_depth = max(max_depth, len(stack))

    try:
        sys.setprofile(profiler)
        check_sort(quick_sort, nums)
    finally:
        sys.setprofile(previous_profiler)
    assert 0 < max_depth <= len(nums).bit_length()


@pytest.mark.parametrize("sort_func", [shell_sort, quick_sort], ids=lambda f: f.__name__)
def test_million_random_integers(sort_func):
    rng = random.Random(42)
    nums = [rng.randint(-1_000_000, 1_000_000) for _ in range(1_000_000)]
    check_sort(sort_func, nums)


@pytest.mark.parametrize("sort_func", [
    bubble_sort, shaker_sort, insertion_sort, shell_sort, gnome_sort,
], ids=lambda f: f.__name__)
def test_million_already_sorted_integers(sort_func):
    check_sort(sort_func, range(1_000_000))


def test_quick_sort_million_equal_integers():
    check_sort(quick_sort, [7] * 1_000_000)
