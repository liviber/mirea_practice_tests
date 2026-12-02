"""Задание 7. Сравнение сортировок на копиях одного исходного массива."""

import argparse
import math
import multiprocessing
from collections.abc import Callable
from random import Random
from statistics import median
from time import perf_counter

from task1 import bubble_sort
from task2 import shaker_sort
from task3 import insertion_sort
from task4 import selection_sort
from task5 import shell_sort
from task6 import gnome_sort


SORTS = (
    bubble_sort, shaker_sort, insertion_sort,
    selection_sort, shell_sort, gnome_sort,
)


def make_array(size: int, seed: int = 42, pattern: str = "random") -> list[int]:
    if size < 0:
        raise ValueError("Размер массива должен быть неотрицательным.")
    if pattern == "sorted":
        return list(range(size))
    if pattern == "reversed":
        return list(range(size, 0, -1))
    if pattern == "equal":
        return [0] * size
    if pattern != "random":
        raise ValueError("Неизвестный вид массива.")

    rng = Random(seed)
    return [rng.randint(-size, size) for _ in range(size)]


def _measure_worker(sort_func, nums, repeat, connection):
    try:
        # Эталон нужен только для проверки, вне измеряемого участка.
        expected = sorted(nums)
        times = []

        for _ in range(repeat):
            data = nums.copy()
            start = perf_counter()
            result = sort_func(data)
            elapsed = perf_counter() - start

            if result is not data or data != expected:
                raise ValueError("Сортировка вернула неверный результат.")
            times.append(elapsed)

        connection.send(("ok", median(times)))
    except Exception as error:
        connection.send(("error", f"{type(error).__name__}: {error}"))
    finally:
        connection.close()


def measure_time(
    sort_func: Callable[[list[int]], list[int]],
    nums: list[int],
    repeat: int = 1,
    timeout: float = 10.0,
) -> float | None:
    """Медиана времени сортировки; None означает незавершенный замер.

    timeout ограничивает весь замер в дочернем процессе, включая подготовку
    и проверку. Сам результат содержит только время вызова сортировки.
    При timeout = 0 ограничения времени нет.
    """
    if repeat < 1:
        raise ValueError("Число повторов должно быть положительным.")
    if not math.isfinite(timeout) or timeout < 0:
        raise ValueError("Лимит должен быть конечным неотрицательным числом.")

    # Процесс позволяет действительно остановить долгую сортировку.
    # spawn работает также в Windows; запуск защищен блоком __main__.
    context = multiprocessing.get_context("spawn")
    receiver, sender = context.Pipe(duplex=False)
    process = context.Process(
        target=_measure_worker, args=(sort_func, nums, repeat, sender),
    )

    try:
        process.start()
        sender.close()
        if not receiver.poll(timeout if timeout else None):
            return None

        try:
            status, value = receiver.recv()
        except EOFError:
            raise RuntimeError("Процесс замера завершился без результата.") from None
        if status != "ok":
            raise RuntimeError(value)
        return value
    finally:
        sender.close()
        receiver.close()
        if process.pid is not None:
            process.join(0.1)
            if process.is_alive():
                process.terminate()
                process.join()
            process.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sizes", nargs="+", type=int, default=[100, 1_000_000])
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--timeout", type=float, default=10.0,
                        help="Лимит замера в секундах; 0 — без ограничения.")
    parser.add_argument("--pattern", default="random",
                        choices=["random", "sorted", "reversed", "equal"])
    args = parser.parse_args()

    if any(size < 0 for size in args.sizes):
        parser.error("Размеры массивов должны быть неотрицательными.")
    if args.repeat < 1:
        parser.error("Число повторов должно быть положительным.")
    if not math.isfinite(args.timeout) or args.timeout < 0:
        parser.error("Лимит должен быть конечным неотрицательным числом.")

    print(f"seed = {args.seed}; повторов: {args.repeat}; вид: {args.pattern}", flush=True)
    for size in args.sizes:
        nums = make_array(size, args.seed, args.pattern)
        print(f"\nn = {size}", flush=True)
        for sort_func in SORTS:
            elapsed = measure_time(sort_func, nums, args.repeat, args.timeout)
            if elapsed is None:
                value = f"лимит {args.timeout:g} с; замер не завершён"
            else:
                value = f"{elapsed:.9f} с"
            print(f"{sort_func.__name__:18} {value}", flush=True)


if __name__ == "__main__":
    main()
