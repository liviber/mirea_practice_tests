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
    # младший разряд лежит первым, ноль хранится как [0]
    return [ord(ch) - 48 for ch in reversed(s)]


def to_string(digits: list[int]) -> str:
    return "".join(map(str, reversed(digits)))


def normalize(d: list[int]) -> list[int]:
    while len(d) > 1 and d[-1] == 0:
        d.pop()
    return d


def compare(a: list[int], b: list[int]) -> int:
    # числа уже без ведущих нулей, поэтому сначала происходит сравнение длины
    if len(a) != len(b):
        return -1 if len(a) < len(b) else 1
    for i in range(len(a) - 1, -1, -1):
        if a[i] != b[i]:
            return -1 if a[i] < b[i] else 1
    return 0


def add(a: list[int], b: list[int]) -> list[int]:
    res: list[int] = []
    carry = 0
    for i in range(max(len(a), len(b))):
        # недостающие разряды считаются нулями
        s = carry + (a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0)
        carry, digit = divmod(s, 10)
        res.append(digit)
    if carry:
        res.append(carry)
    return normalize(res)


def sub(a: list[int], b: list[int]) -> list[int]:
    res: list[int] = []
    borrow = 0
    for i in range(len(a)):
        cur = a[i] - borrow - (b[i] if i < len(b) else 0)
        if cur < 0:  # занимает десяток у следующего разряда
            cur += 10
            borrow = 1
        else:
            borrow = 0
        res.append(cur)
    if borrow or len(b) > len(a):
        raise ValueError("вычитаемое больше уменьшаемого")
    return normalize(res)


def subtract_signed(a: list[int], b: list[int]) -> str:
    c = compare(a, b)
    if c == 0:
        return "0"
    if c > 0:
        return to_string(sub(a, b))
    return "-" + to_string(sub(b, a))  # из большего вычитается меньшее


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
    print("A + B =", to_string(add(a, b)))
    print("A - B =", subtract_signed(a, b))


if __name__ == "__main__":
    main()
