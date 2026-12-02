import random
import sys
import time

from task_4_multiply_column import multiply_column

DIGITS = frozenset("0123456789")
KARATSUBA_THRESHOLD = 48  # на коротких числах срезы и рекурсия дороже столбика
MAX_PRINT_DIGITS = 200


def parse_number(text: str) -> list[int]:
    s = text.strip()
    if not s:
        raise ValueError("пустой ввод")
    if s[0] == "-":
        raise ValueError("отрицательные числа не поддерживаются")
    if not all(ch in DIGITS for ch in s):
        raise ValueError("число должно состоять только из символов 0-9")
    s = s.lstrip("0") or "0"
    # цифры хранятся от младшей к старшей, поэтому младшая половина лежит в начале
    return [ord(ch) - 48 for ch in reversed(s)]


def to_string(digits: list[int]) -> str:
    return "".join(map(str, reversed(digits)))


def normalize(d: list[int]) -> list[int]:
    while len(d) > 1 and d[-1] == 0:
        d.pop()
    return d


def add_digits(a: list[int], b: list[int]) -> list[int]:
    res = []
    carry = 0
    for i in range(max(len(a), len(b))):
        s = carry + (a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0)
        carry, d = divmod(s, 10)
        res.append(d)
    if carry:
        res.append(carry)
    return normalize(res)


def sub_digits(a: list[int], b: list[int]) -> list[int]:
    res = []
    borrow = 0
    # половины могут содержать ведущие нули, поэтому учитываются длины обеих
    for i in range(max(len(a), len(b))):
        cur = (a[i] if i < len(a) else 0) - borrow - (b[i] if i < len(b) else 0)
        if cur < 0:
            cur += 10
            borrow = 1
        else:
            borrow = 0
        res.append(cur)
    if borrow:
        raise ValueError("вычитаемое больше уменьшаемого")
    return normalize(res)


def add_into(res: list[int], x: list[int], offset: int) -> None:
    # добавляется x со сдвигом на offset разрядов прямо в res
    carry = 0
    i = offset
    for d in x:
        cur = res[i] + d + carry
        if cur >= 10:
            res[i] = cur - 10
            carry = 1
        else:
            res[i] = cur
            carry = 0
        i += 1
    while carry:  # поскольку перенос может выйти за разряды x
        cur = res[i] + 1
        if cur == 10:
            res[i] = 0
        else:
            res[i] = cur
            carry = 0
        i += 1


def multiply_karatsuba(a: list[int], b: list[int]) -> list[int]:
    if min(len(a), len(b)) <= KARATSUBA_THRESHOLD:
        return multiply_column(a, b)

    n = max(len(a), len(b))
    k = (n + 1) // 2  # при нечётной длине лишняя цифра остаётся в младшей половине
    a0, a1 = a[:k], a[k:]
    b0, b1 = b[:k], b[k:]

    z0 = multiply_karatsuba(a0, b0)
    z2 = multiply_karatsuba(a1, b1)
    z1 = multiply_karatsuba(add_digits(a0, a1), add_digits(b0, b1))
    # получаю a0*b1 + a1*b0 вычитанием уже посчитанных произведений
    z1 = sub_digits(sub_digits(z1, z0), z2)

    # собираю z0 + z1*10^k + z2*10^(2*k) с запасом на старший разряд
    res = [0] * (2 * n + 1)
    res[:len(z0)] = z0
    add_into(res, z1, k)
    add_into(res, z2, 2 * k)
    return normalize(res)


def random_number(n: int) -> list[int]:
    if n < 1:
        raise ValueError("длина должна быть не меньше 1")
    if n > sys.maxsize // 2:
        raise ValueError("длина превышает предельный размер списка для произведения")
    # старшая цифра ненулевая, чтобы получилось ровно n цифр
    return [random.randint(0, 9) for _ in range(n - 1)] + [random.randint(1, 9)]


def timed(func, a, b):
    start = time.perf_counter()
    result = func(a, b)
    return result, time.perf_counter() - start


def show(label: str, digits: list[int]) -> None:
    s = to_string(digits)
    if len(s) > MAX_PRINT_DIGITS:
        s = f"{s[:30]}...{s[-30:]} ({len(s)} цифр)"
    print(f"{label} {s}")


def main() -> None:
    print("1 - ввести два числа вручную")
    print("2 - сгенерировать два случайных числа заданной длины")
    try:
        choice = input("Выбор: ").strip()
        if choice == "1":
            a = parse_number(input("Первое число: "))
            b = parse_number(input("Второе число: "))
        elif choice == "2":
            n = int(input("Сколько цифр в каждом числе: ").strip())
            a, b = random_number(n), random_number(n)
        else:
            print("Нужно ввести 1 или 2")
            return
    except EOFError:
        print("\nОшибка ввода: ввод прерван")
        return
    except ValueError as e:
        print("Ошибка ввода:", e)
        return

    res_col, t_col = timed(multiply_column, a, b)
    res_kar, t_kar = timed(multiply_karatsuba, a, b)

    show("Столбиком:", res_col)
    show("Карацуба: ", res_kar)
    print("Результаты совпадают" if res_col == res_kar else "ОШИБКА: результаты различаются!")
    print(f"Время столбиком: {t_col:.6f} с")
    print(f"Время Карацубы:  {t_kar:.6f} с")
    if t_kar > 0 and t_col > 0:
        print(f"Столбик/Карацуба: {t_col / t_kar:.2f}x")


if __name__ == "__main__":
    main()
