"""Задание 9. Быстрая сортировка без рекурсии; § 7.1.2, алгоритм 7.4."""

from random import randrange


def quick_sort(nums: list[int]) -> list[int]:
    if len(nums) < 2:
        return nums

    f, l = 0, len(nums) - 1
    stack = []

    while True:
        while f < l:
            # Как в книге: случайный разделитель переносим в начало.
            k = randrange(f, l + 1)
            nums[f], nums[k] = nums[k], nums[f]
            x = nums[f]
            i, j = f + 1, l

            while True:
                # Проверки границ заменяют фиктивный элемент справа.
                while i <= j and nums[i] < x:
                    i += 1
                while i <= j and nums[j] > x:
                    j -= 1
                if i >= j:
                    break
                nums[i], nums[j] = nums[j], nums[i]
                # Продвигаемся и при равных ключах, иначе будет зацикливание.
                i += 1
                j -= 1

            nums[f], nums[j] = nums[j], nums[f]

            # Разделитель уже на месте. Большую часть откладываем,
            # меньшую обрабатываем сразу: в стеке O(log n) пар границ.
            if j - f < l - j:
                if j + 1 < l:
                    stack.append((j + 1, l))
                l = j - 1
            else:
                if f < j - 1:
                    stack.append((f, j - 1))
                f = j + 1

        if not stack:
            return nums
        f, l = stack.pop()


if __name__ == "__main__":
    a = list(map(int, input().split()))
    print(*quick_sort(a))
