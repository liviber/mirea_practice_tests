"""Задание 8. Вставки с двоичным поиском и сравнение с простыми вставками."""

import argparse
import sys
from random import Random
from statistics import median
from time import perf_counter

from task3 import insertion_sort


def binary_insertion_sort(nums: list[int]) -> list[int]:
    for i in range(1, len(nums)):
        x = nums[i]
        if nums[i - 1] <= x:
            continue

        # Вставка из § 7.1.1: место для x ищем половинным делением.
        # В полуинтервале [left, right) ищем первый элемент строго больше x.
        left, right = 0, i
        while left < right:
            middle = (left + right) // 2
            if x < nums[middle]:
                right = middle
            else:
                left = middle + 1

        # Сдвиги остаются линейными, но уже не требуют сравнений ключей.
        # Поэлементный сдвиг обходится без временного среза массива.
        j = i
        while j > left:
            nums[j] = nums[j - 1]
            j -= 1
        nums[left] = x

    return nums


def compare_times(nums: list[int], repeat: int = 5) -> dict[str, float]:
    if repeat < 1:
        raise ValueError("Число повторов должно быть положительным.")

    funcs = (insertion_sort, binary_insertion_sort)
    times = {func.__name__: [] for func in funcs}
    expected = sorted(nums)

    for attempt in range(repeat):
        # Меняем очередность, чтобы одна функция не была постоянно первой.
        order = funcs if attempt % 2 == 0 else funcs[::-1]
        for func in order:
            data = nums.copy()
            start = perf_counter()
            result = func(data)
            elapsed = perf_counter() - start
            if result is not data or data != expected:
                raise ValueError("Сортировка вернула неверный результат.")
            times[func.__name__].append(elapsed)

    return {name: median(values) for name, values in times.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", action="store_true",
                        help="Сравнить время на сгенерированном случайном массиве.")
    parser.add_argument("--size", type=int, default=5_000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--repeat", type=int, default=5)
    args = parser.parse_args()
    if args.size < 0:
        parser.error("Размер массива должен быть неотрицательным.")
    if args.repeat < 1:
        parser.error("Число повторов должно быть положительным.")

    if args.benchmark:
        rng = Random(args.seed)
        nums = [rng.randint(-args.size, args.size) for _ in range(args.size)]
        output = sys.stdout
        print(f"n = {args.size}; seed = {args.seed}; повторов: {args.repeat}")
    else:
        nums = list(map(int, input().split()))
        print(*binary_insertion_sort(nums.copy()))
        output = sys.stderr

    times = compare_times(nums, args.repeat)
    for name, elapsed in times.items():
        print(f"{name:22} {elapsed:.9f} с", file=output)
    ordinary = times["insertion_sort"]
    binary = times["binary_insertion_sort"]
    speedup = ordinary / binary if binary else float("inf")
    print(f"Отношение времени обычных вставок к двоичным: {speedup:.3f}", file=output)


if __name__ == "__main__":
    main()
