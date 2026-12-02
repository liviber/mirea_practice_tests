"""Задание 1. Пузырьковая сортировка; Рейнгольд и др., § 7.1.2."""

def bubble_sort(nums: list[int]) -> list[int]:
    b = len(nums) - 1

    while b > 0:
        last = 0
        for j in range(b):
            if nums[j] > nums[j + 1]:
                nums[j], nums[j + 1] = nums[j + 1], nums[j]
                last = j

        # Правее последнего обмена элементы уже на своих местах.
        # Если обменов не было, last = 0 и сортировка закончена.
        b = last

    return nums


if __name__ == "__main__":
    a = list(map(int, input().split()))
    print(*bubble_sort(a))
