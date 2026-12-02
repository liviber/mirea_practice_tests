"""Задание 4. Сортировка выбором; Рейнгольд и др., § 7.1.3."""

def selection_sort(nums: list[int]) -> list[int]:
    for i in range(len(nums) - 1):
        smallest = i
        for j in range(i + 1, len(nums)):
            if nums[j] < nums[smallest]:
                smallest = j

        # Минимум оставшейся части занимает очередную позицию.
        if smallest != i:
            nums[i], nums[smallest] = nums[smallest], nums[i]

    return nums


if __name__ == "__main__":
    a = list(map(int, input().split()))
    print(*selection_sort(a))
