"""Задание 2. Шейкерная сортировка — развитие обменов из § 7.1.2."""

def shaker_sort(nums: list[int]) -> list[int]:
    left, right = 0, len(nums) - 1

    while left < right:
        last = left
        for j in range(left, right):
            if nums[j] > nums[j + 1]:
                nums[j], nums[j + 1] = nums[j + 1], nums[j]
                last = j
        right = last

        # Обратный проход переносит минимум к левой границе.
        last = right
        for j in range(right, left, -1):
            if nums[j - 1] > nums[j]:
                nums[j - 1], nums[j] = nums[j], nums[j - 1]
                last = j
        left = last

    return nums


if __name__ == "__main__":
    a = list(map(int, input().split()))
    print(*shaker_sort(a))
