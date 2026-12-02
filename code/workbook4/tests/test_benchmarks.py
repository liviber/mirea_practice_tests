import math
import multiprocessing
import os
import time

import pytest

from task3 import insertion_sort
from task7 import SORTS, make_array, measure_time
from task8 import compare_times


def slow_sort(nums):
    time.sleep(60)
    return nums


def wrong_sort(nums):
    return nums


def failing_sort(nums):
    raise ValueError("test failure")


def crashing_sort(nums):
    os._exit(7)


@pytest.mark.parametrize("sort_func", SORTS, ids=lambda func: func.__name__)
def test_measurement_verifies_result_and_preserves_input(sort_func):
    nums = [3, -1, 2, 0, 2]
    elapsed = measure_time(sort_func, nums, repeat=2, timeout=10)
    assert nums == [3, -1, 2, 0, 2]
    assert elapsed is not None
    assert math.isfinite(elapsed) and elapsed >= 0


def test_timeout_stops_process():
    before = {process.pid for process in multiprocessing.active_children()}
    start = time.monotonic()
    assert measure_time(slow_sort, [], timeout=0.1) is None
    assert time.monotonic() - start < 10
    after = {process.pid for process in multiprocessing.active_children()}
    assert after == before


def test_timeout_can_be_disabled():
    assert measure_time(insertion_sort, [2, 1], timeout=0) >= 0


@pytest.mark.parametrize("sort_func, message", [
    (wrong_sort, "неверный результат"), (failing_sort, "test failure"),
    (crashing_sort, "без результата"),
])
def test_worker_failure_is_not_reported_as_a_success(sort_func, message):
    with pytest.raises(RuntimeError, match=message):
        measure_time(sort_func, [2, 1], timeout=10)


@pytest.mark.parametrize("timeout", [-1, float("nan"), float("inf"), -float("inf")])
def test_bad_timeout(timeout):
    with pytest.raises(ValueError):
        measure_time(insertion_sort, [], timeout=timeout)


def test_bad_repeat():
    with pytest.raises(ValueError):
        measure_time(insertion_sort, [], repeat=0)
    with pytest.raises(ValueError):
        compare_times([], repeat=0)


@pytest.mark.parametrize("pattern", ["random", "sorted", "reversed", "equal"])
@pytest.mark.parametrize("size", [0, 1, 100])
def test_array_generation(size, pattern):
    nums = make_array(size, seed=42, pattern=pattern)
    assert len(nums) == size
    assert nums == make_array(size, seed=42, pattern=pattern)
    if pattern == "sorted":
        assert nums == list(range(size))
    elif pattern == "reversed":
        assert nums == list(range(size, 0, -1))
    elif pattern == "equal":
        assert nums == [0] * size
    else:
        assert all(-size <= value <= size for value in nums)


def test_invalid_array_generation():
    with pytest.raises(ValueError):
        make_array(-1)
    with pytest.raises(ValueError):
        make_array(1, pattern="unknown")


@pytest.mark.parametrize("nums", [[], [0], [3, 2, 1], [1, 1, -1, 0], list(range(100))])
def test_insertion_comparison_uses_copies(nums):
    original = nums.copy()
    times = compare_times(nums, repeat=2)
    assert nums == original
    assert set(times) == {"insertion_sort", "binary_insertion_sort"}
    assert all(math.isfinite(value) and value >= 0 for value in times.values())
