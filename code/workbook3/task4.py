DIGITS = frozenset("0123456789")


def parse_number(text: str) -> list[int]:
    s = text.strip()
    if not s:
        raise ValueError("пустой ввод")
    if s[0] == "-":
        raise ValueError("отрицательные числа не поддерживаются")
    if not all(ch in DIGITS for ch in s):
        raise ValueError("число должно состоять только из символов 0-9")
    s = s.lstrip("0") or "0"
    # цифры хранятся от младшей к старшей
    return [ord(ch) - 48 for ch in reversed(s)]


def to_string(digits: list[int]) -> str:
    return "".join(map(str, reversed(digits)))


def normalize(d: list[int]) -> list[int]:
    while len(d) > 1 and d[-1] == 0:
        d.pop()
    return d


def multiply_column(a: list[int], b: list[int]) -> list[int]:
    n = len(a)
    res = [0] * (n + len(b))  # столько цифр достаточно для произведения
    for i, bi in enumerate(b):
        if bi == 0:
            continue
        carry = 0
        # строка для цифры b[i] сдвинута на i разрядов
        for j, aj in enumerate(a):
            cur = res[i + j] + aj * bi + carry
            carry, res[i + j] = divmod(cur, 10)
        res[i + n] = carry  # предыдущие строки до этого разряда не доходили
    return normalize(res)


def main() -> None:
    try:
        a = parse_number(input("Первое число: "))
        b = parse_number(input("Второе число: "))
    except EOFError:
        print("\nОшибка ввода: ввод прерван")
        return
    except ValueError as e:
        print("Ошибка ввода:", e)
        return
    print("A * B =", to_string(multiply_column(a, b)))


if __name__ == "__main__":
    main()
