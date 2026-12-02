"""Задание 3. Простые вставки; Рейнгольд и др., § 7.1.1."""

def insertion_sort(nums: list[int]) -> list[int]:
    for i in range(1, len(nums)):
        x = nums[i]
        j = i - 1

        # Префикс до i упорядочен. Освобождаем в нем место для x.
        # Проверка j >= 0 заменяет фиктивный элемент -∞ из книги.
        while j >= 0 and nums[j] > x:
            nums[j + 1] = nums[j]
            j -= 1
        nums[j + 1] = x

    return nums


if __name__ == "__main__":
    a = list(map(int, input().split()))
    print(*insertion_sort(a))
