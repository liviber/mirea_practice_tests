import time

DIGITS = frozenset("0123456789")
BISECT_LIMIT = 300  # ограничиваем второй расчёт из-за умножений на каждом шаге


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


def is_zero(a: list[int]) -> bool:
    return len(a) == 1 and a[0] == 0


def compare(a: list[int], b: list[int]) -> int:
    # ведущие нули уже убраны, длины можно сравнивать сразу
    if len(a) != len(b):
        return -1 if len(a) < len(b) else 1
    for i in range(len(a) - 1, -1, -1):
        if a[i] != b[i]:
            return -1 if a[i] < b[i] else 1
    return 0


def add(a: list[int], b: list[int]) -> list[int]:
    res = []
    carry = 0
    for i in range(max(len(a), len(b))):
        s = carry + (a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0)
        carry, d = divmod(s, 10)
        res.append(d)
    if carry:
        res.append(carry)
    return normalize(res)


def sub(a: list[int], b: list[int]) -> list[int]:
    res = []
    borrow = 0
    for i in range(len(a)):
        cur = a[i] - borrow - (b[i] if i < len(b) else 0)
        if cur < 0:
            cur += 10
            borrow = 1
        else:
            borrow = 0
        res.append(cur)
    if borrow or len(b) > len(a):
        raise ValueError("вычитаемое больше уменьшаемого")
    return normalize(res)


def multiply_column(a: list[int], b: list[int]) -> list[int]:
    n, m = len(a), len(b)
    res = [0] * (n + m)
    for i in range(m):
        bi = b[i]
        if bi == 0:
            continue
        carry = 0
        for j in range(n):
            cur = res[i + j] + a[j] * bi + carry
            carry, res[i + j] = divmod(cur, 10)
        res[i + n] += carry
    return normalize(res)


def half(a: list[int]) -> list[int]:
    res = [0] * len(a)
    rem = 0
    for i in range(len(a) - 1, -1, -1):
        # остаток от старшего разряда переходит десятком в младший
        cur = rem * 10 + a[i]
        res[i], rem = divmod(cur, 2)
    return normalize(res)


def _check_divisor(b: list[int]) -> None:
    if is_zero(b):
        raise ZeroDivisionError("деление на ноль")


def divmod_bisect(a: list[int], b: list[int]) -> tuple[list[int], list[int]]:
    _check_divisor(b)
    if compare(a, b) < 0:
        return [0], a[:]

    # ищем частное между lo и hi, сохраняя b*lo <= a < b*hi
    # степень десяти подобрана так, чтобы у b*hi было больше цифр, чем у a
    lo = [0]
    hi = [0] * (len(a) - len(b) + 1) + [1]
    while True:
        if compare(sub(hi, lo), [1]) == 0:  # между соседними границами целых больше нет
            break
        mid = half(add(lo, hi))
        if compare(multiply_column(b, mid), a) <= 0:
            lo = mid
        else:
            hi = mid
    quotient = lo
    remainder = sub(a, multiply_column(b, quotient))
    return quotient, remainder


def divmod_column(a: list[int], b: list[int]) -> tuple[list[int], list[int]]:
    _check_divisor(b)
    quotient = [0] * len(a)
    rem = [0]
    for i in range(len(a) - 1, -1, -1):
        rem.insert(0, a[i])  # сносим следующую цифру, получая rem*10 + a[i]
        normalize(rem)
        digit = 0
        while compare(rem, b) >= 0:  # после сноса rem < 10*b, хватит максимум 9 вычитаний
            rem = sub(rem, b)
            digit += 1
        quotient[i] = digit
    return normalize(quotient), rem


def timed(func, a, b):
    start = time.perf_counter()
    result = func(a, b)
    return result, time.perf_counter() - start


def main() -> None:
    try:
        a = parse_number(input("Делимое A: "))
        b = parse_number(input("Делитель B: "))
        _check_divisor(b)
    except EOFError:
        print("\nОшибка ввода: ввод прерван")
        return
    except ValueError as e:
        print("Ошибка ввода:", e)
        return
    except ZeroDivisionError as e:
        print("Ошибка:", e)
        return

    (q, r), t = timed(divmod_column, a, b)
    print(f"Частное:  {to_string(q)}")
    print(f"Остаток:  {to_string(r)}")
    print(f"(уголком: {t:.6f} с)")

    if len(a) <= BISECT_LIMIT:
        (q2, r2), t2 = timed(divmod_bisect, a, b)
        print(f"(половинным делением: {t2:.6f} с; "
              f"{'результат совпал' if (q2, r2) == (q, r) else 'ОШИБКА: результат различается!'})")
    else:
        print(f"Метод половинного деления пропущен: числа длиннее {BISECT_LIMIT} цифр, он слишком медленный.")


if __name__ == "__main__":
    main()
