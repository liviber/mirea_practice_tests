"""Задание 6. Гномья сортировка: один цикл, только соседние обмены."""

def gnome_sort(nums: list[int]) -> list[int]:
    i = 1

    while i < len(nums):
        # Слева от i порядок восстановлен; у начала отступать некуда.
        if i == 0 or nums[i - 1] <= nums[i]:
            i += 1
        else:
            nums[i - 1], nums[i] = nums[i], nums[i - 1]
            i -= 1

    return nums


if __name__ == "__main__":
    a = list(map(int, input().split()))
    print(*gnome_sort(a))
