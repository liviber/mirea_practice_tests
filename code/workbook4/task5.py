"""Задание 5. Сортировка Шелла: проходы вставками с убывающим шагом."""

def shell_sort(nums: list[int]) -> list[int]:
    gap = len(nums) // 2

    while gap > 0:
        # Схема вставки из § 7.1.1, но соседние элементы разделены gap.
        for i in range(gap, len(nums)):
            x = nums[i]
            j = i
            while j >= gap and nums[j - gap] > x:
                nums[j] = nums[j - gap]
                j -= gap
            nums[j] = x

        # Последний проход с gap = 1 упорядочивает весь массив.
        gap //= 2

    return nums


if __name__ == "__main__":
    a = list(map(int, input().split()))
    print(*shell_sort(a))
