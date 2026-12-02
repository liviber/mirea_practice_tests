"""Граничные случаи для заданий 1–6. Запуск python test_edge_cases.py."""

import io
import random
import subprocess
import sys
from contextlib import redirect_stdout
from unittest.mock import patch

import task_1_add_sub as t1
import task_2_fast_add_binary as t2
import task_3_fast_add_decimal as t3
import task_4_multiply_column as t4
import task_5_karatsuba as t5
import task_6_division as t6

checks = 0


def check(cond, msg):
    global checks
    checks += 1
    if not cond:
        raise AssertionError(msg)


def dec(x):
    return t1.parse_number(str(x))


def undec(d):
    return int(t1.to_string(d))


def raises(exc, func, *args):
    try:
        func(*args)
    except exc:
        return True
    return False


def edge_values():
    vals = {0, 1, 2, 5, 9, 10, 11, 99, 100, 101, 999, 1000, 1001, 12345, 54321}
    for k in (1, 2, 3, 4, 5, 9, 10, 17, 18, 19, 47, 48, 49, 50, 63, 64, 65, 100, 255, 256, 257):
        vals |= {10**k, 10**k - 1, 10**k + 1, 5 * 10**k, 2 * 10**k - 1}
    return sorted(vals)


def random_numbers(count, max_len):
    out = []
    for _ in range(count):
        n = random.randint(1, max_len)
        out.append(int("".join(random.choice("0123456789") for _ in range(n)) or "0"))
    return out


def test_parsing():
    invalid = ("", "   ", "-5", "-0", "+5", "12a", "1 2", "1_000", "1.5", "1e5",
               "²", "٣٤", "１２", "\n", "1\x002", "\ufeff1", "1\u200b2", "1\n2", "9" * 6000 + "x")
    for mod in (t1, t3, t4, t5, t6):
        check(mod.parse_number("0") == [0], "0")
        check(mod.parse_number("000") == [0], "000 -> 0")
        check(mod.parse_number("  0012  ") == [2, 1], "пробелы и ведущие нули")
        check(mod.parse_number("9" * 50) == [9] * 50, "много девяток")
        check(mod.parse_number("\t00" + "0" * 6000 + "12\r\n") == [2, 1], "тысячи ведущих нулей")
        for bad in invalid:
            check(raises(ValueError, mod.parse_number, bad), f"{mod.__name__}: {bad[:30]!r}")
    check(t2.parse_binary("0010") == [0, 1], "двоичный парсинг")
    check(t2.parse_binary("0") == [0], "двоичный ноль")
    check(t2.parse_binary(" " + "0" * 6000 + "101\t") == [1, 0, 1], "ведущие нули в двоичном числе")
    for bad in ("", "2", "10201", "-1", "1 0", "0b11", "１０", "1\x000", "1" * 6000 + "2"):
        check(raises(ValueError, t2.parse_binary, bad), f"двоичный: отвергнуть {bad[:30]!r}")


def test_task1():
    vals = edge_values()
    pairs = [(a, b) for a in vals[:25] for b in vals[:25]]
    pairs += [(random.choice(vals), random.choice(vals)) for _ in range(400)]
    pairs += list(zip(random_numbers(300, 120), random_numbers(300, 120)))
    for a, b in pairs:
        da, db = dec(a), dec(b)
        check(undec(t1.add(da, db)) == a + b, f"add {a}+{b}")
        check(t1.subtract_signed(da, db) == str(a - b), f"sub {a}-{b}")
        check(t1.compare(da, db) == (a > b) - (a < b), f"cmp {a} {b}")
        check(t1.to_string(t1.add(da, db)) == str(a + b), "без ведущих нулей")
    check(t1.subtract_signed(dec(5), dec(5)) == "0", "ноль без знака")
    check(t1.subtract_signed(dec(0), dec(0)) == "0", "0 - 0")
    check(raises(ValueError, t1.sub, dec(1), dec(2)), "sub требует a >= b")
    check(raises(ValueError, t1.sub, dec(5), dec(1000)), "sub: b длиннее a")
    # входные списки не должны изменяться
    da, db = dec(999), dec(1)
    t1.add(da, db)
    t1.subtract_signed(da, db)
    check(da == [9, 9, 9] and db == [1], "входные данные не испорчены")
    n = 6000
    all_nines = t1.parse_number("9" * n)
    power = t1.parse_number("1" + "0" * n)
    check(t1.add(all_nines, [1]) == power, "перенос через 6000 цифр")
    check(t1.sub(power, [1]) == all_nines, "заём через 6000 цифр")
    check(t1.subtract_signed([1], power) == "-" + "9" * n, "заём с отрицательным результатом")


def test_task2():
    # пример с рисунка 1
    a, b = t2.parse_binary("0100011100"), t2.parse_binary("0101110111")
    _, _, steps, res = t2.fast_add_binary(a, b)
    check(t2.to_string(res) == "1010010011", "рис. 1: результат")
    check(len(steps) == 4, "рис. 1: четыре шага")
    check(t2.to_string(steps[0][0]) == "00011010" + "11", "рис. 1: первая сумма")
    check(t2.to_string(steps[0][1])[-10:] == "1000101000", "рис. 1: первые переносы")
    check(not any(steps[-1][1]), "последние переносы нулевые")

    def to_bin(x):
        return t2.parse_binary(bin(x)[2:])

    vals = [0, 1, 2, 3, 7, 8, 255, 256, 2**63 - 1, 2**63, 2**64, 2**200 - 1, 2**200]
    pairs = [(x, y) for x in vals for y in vals]
    pairs += [(random.getrandbits(random.randint(1, 300)), random.getrandbits(random.randint(1, 300)))
              for _ in range(500)]
    for x, y in pairs:
        _, _, steps, res = t2.fast_add_binary(to_bin(x), to_bin(y))
        check(int(t2.to_string(res), 2) == x + y, f"bin add {x}+{y}")
        check(len(steps) <= len(to_bin(max(x, y))) + 2, "число шагов ограничено шириной")
    # при 111...1 + 1 перенос проходит через весь массив
    n = 64
    _, _, steps, res = t2.fast_add_binary([1] * n, [1])
    check(t2.to_string(res) == "1" + "0" * n, "2^n - 1 + 1")


def test_task3():
    vals = edge_values()
    pairs = [(a, b) for a in vals[:30] for b in vals[:30]]
    pairs += list(zip(random_numbers(400, 150), random_numbers(400, 150)))
    for x, y in pairs:
        _, _, steps, res = t3.fast_add_decimal(dec(x), dec(y))
        check(undec(res) == x + y, f"dec fast add {x}+{y}")
        check(all(d in (0, 1) for d in steps[-1][1]) and not any(steps[-1][1]), "последние переносы нулевые")
        check(all(c in (0, 1) for _, carry in steps for c in carry), "переносы только 0/1")
    _, _, steps, res = t3.fast_add_decimal([9] * 30, [1])
    check(t3.to_string(res) == "1" + "0" * 30, "99..9 + 1")


def test_addition_steps():
    variants = ((t2, t2.fast_add_binary, t2.parse_binary, 2),
                (t3, t3.fast_add_decimal, t3.parse_number, 10))
    for mod, add, parse, base in variants:
        for n in (1, 39, 40, 1024):
            a, b = parse(str(base - 1) * n), [1]
            a_pad, b_pad, steps, result = add(a, b)
            check(len(a_pad) == len(b_pad) == len(steps) == n + 1, f"основание {base}, ширина {n + 1}")
            check(result == [0] * n + [1], f"цепочка из {n} переносов")
            check(a == [base - 1] * n and b == [1], "слагаемые не изменились")
            x, y = a_pad, b_pad
            for index, (partial, carry) in enumerate(steps):
                expected_carry, expected_partial = zip(*(divmod(d + e, base) for d, e in zip(x, y)))
                check(tuple(partial) == expected_partial, f"поразрядная сумма на шаге {index + 1}")
                check(tuple(carry) == (0,) + expected_carry[:-1], f"сдвиг переносов на шаге {index + 1}")
                x, y = partial, carry
            check(not any(y), "последний шаг без переносов")

        n = 40
        output = run_main(mod, [str(base - 1) * n, "1"])
        rows = [line.split() for line in output.splitlines() if line.startswith(("Сумма ", "Перенос "))]
        check(len(rows) == 2 * (n + 1), "вывод содержит все строки таблицы для длинного числа")
        check(all(len(row) == n + 3 for row in rows), "числа выровнены по разрядам")
        check(rows[-1] == ["Перенос", str(n + 1)] + ["0"] * (n + 1), "последняя строка переносов")
        check(f"Шагов: {n + 1}" in output, "напечатано точное число шагов")
        check(output.endswith(" = 1" + "0" * n + "\n"), "напечатана итоговая сумма")


def test_multiplication():
    vals = edge_values()
    pairs = [(a, b) for a in vals[:30] for b in vals[:30]]
    pairs += list(zip(random_numbers(300, 150), random_numbers(300, 150)))
    for x, y in pairs:
        check(undec(t4.multiply_column(dec(x), dec(y))) == x * y, f"col {x}*{y}")
        check(undec(t5.multiply_column(dec(x), dec(y))) == x * y, f"col5 {x}*{y}")
        check(undec(t5.multiply_karatsuba(dec(x), dec(y))) == x * y, f"kar {x}*{y}")
    check(t4.multiply_column([0], dec(12345)) == [0], "0 * X")
    check(t4.multiply_column(dec(12345), [0]) == [0], "X * 0")
    check(t4.multiply_column([1], dec(777)) == dec(777), "1 * X")
    check(t4.multiply_column(dec(10**50), dec(10**50)) == dec(10**100), "степени десятки")

    # проверяем длины вокруг порога Карацубы, степени двойки и числа разной длины
    th = t5.KARATSUBA_THRESHOLD
    lengths = sorted({1, 2, 3, th - 1, th, th + 1, th + 2, 2 * th - 1, 2 * th, 2 * th + 1,
                      127, 128, 129, 255, 256, 257, 500, 1023, 1024, 1025})
    for la in lengths:
        for lb in lengths:
            if la * lb > 600 * 600:
                continue
            x = random.randint(10 ** (la - 1), 10**la - 1) if la > 1 else random.randint(1, 9)
            y = random.randint(10 ** (lb - 1), 10**lb - 1) if lb > 1 else random.randint(1, 9)
            check(undec(t5.multiply_karatsuba(dec(x), dec(y))) == x * y, f"kar len {la}x{lb}")
    # сплошные девятки дают длинные цепочки переносов
    for n in (th, th + 1, 2 * th, 333, 700):
        x = 10**n - 1
        check(undec(t5.multiply_karatsuba(dec(x), dec(x))) == x * x, f"kar 9s n={n}")
        check(undec(t5.multiply_karatsuba(dec(x), dec(10**n))) == x * 10**n, f"kar 9s*10^n n={n}")
    # одно число длинное, другое «0» или «1»
    big = dec(random.randint(10**999, 10**1000))
    check(t5.multiply_karatsuba(big, [0]) == [0], "kar: X * 0")
    check(t5.multiply_karatsuba([0], big) == [0], "kar: 0 * X")
    check(t5.multiply_karatsuba(big, [1]) == big, "kar: X * 1")
    # большие числа
    x, y = random.randint(10**1999, 10**2000), random.randint(10**1999, 10**2000)
    check(undec(t5.multiply_karatsuba(dec(x), dec(y))) == x * y, "kar 2000 цифр")
    x, y = 10**2500 + 1, 10 ** (th + 1) - 1
    for multiply in (t4.multiply_column, t5.multiply_karatsuba):
        check(undec(multiply(dec(x), dec(y))) == x * y, "2501 цифра с пустой старшей половиной второго числа")
        check(undec(multiply(dec(y), dec(x))) == x * y, "тот же случай с обратным порядком множителей")
        check(multiply(dec(x), [0] * 100) == [0], "ноль с ведущими нулями")
    for n in (1, th, th + 1, 1024):
        digits = t5.random_number(n)
        check(len(digits) == n and digits[-1] != 0, f"генерация числа длины {n}")
    for n in (0, -1, sys.maxsize // 2 + 1, 10**100):
        check(raises(ValueError, t5.random_number, n), f"невозможная длина {n}")
    # входные данные не изменяются
    a, b = dec(10**200 - 1), dec(10**200 - 3)
    a_copy, b_copy = a[:], b[:]
    t5.multiply_karatsuba(a, b)
    check(a == a_copy and b == b_copy, "Карацуба не портит входные списки")


def test_division():
    vals = edge_values()
    pairs = [(a, b) for a in vals[:35] for b in vals[:35] if b != 0]
    pairs += [(a, b) for a, b in zip(random_numbers(300, 80), random_numbers(300, 40)) if b != 0]
    pairs += [(10**k, 10**j) for k in range(0, 40, 3) for j in range(0, 40, 4)]
    pairs += [(10**k - 1, 9) for k in range(1, 40, 5)] + [(10**k - 1, 10**k - 1) for k in range(1, 30, 7)]
    pairs += [(a * b + b - 1, b) for a, b in [(7, 13), (10**20, 10**10 + 7), (123456789, 987654321)]]
    for a, b in pairs:
        q_exp, r_exp = divmod(a, b)
        for name, func in (("column", t6.divmod_column), ("bisect", t6.divmod_bisect)):
            q, r = func(dec(a), dec(b))
            check((undec(q), undec(r)) == (q_exp, r_exp), f"{name}: {a} / {b}")
            check(t6.to_string(q) == str(q_exp), "частное без ведущих нулей")
            check(t6.to_string(r) == str(r_exp), "остаток без ведущих нулей")
    for func in (t6.divmod_column, t6.divmod_bisect):
        check(raises(ZeroDivisionError, func, dec(5), [0]), "деление на ноль")
        check(raises(ZeroDivisionError, func, [0], [0]), "0 / 0")
        check(func([0], dec(7)) == ([0], [0]), "0 / B")
        check(func(dec(5), dec(7)) == ([0], dec(5)), "A < B")
        check(func(dec(7), dec(7)) == ([1], [0]), "A == B")
        check(func(dec(7), [1]) == (dec(7), [0]), "A / 1")
    # входные списки не изменяются
    a, b = dec(123456789012345678901234567890), dec(98765432109)
    a_copy, b_copy = a[:], b[:]
    t6.divmod_column(a, b)
    t6.divmod_bisect(a, b)
    check(a == a_copy and b == b_copy, "деление не портит входные списки")
    # большое деление уголком
    x, y = random.randint(10**799, 10**800), random.randint(10**399, 10**400)
    q, r = t6.divmod_column(dec(x), dec(y))
    check((undec(q), undec(r)) == divmod(x, y), "деление 800 / 400 цифр")
    q, r = t6.divmod_column(t6.parse_number("9" * 6000), [9])
    check(q == [1] * 6000 and r == [0], "деление 6000 девяток на 9")
    a = 10**70 - 1
    b = 10**34 + 9
    for remainder in (0, 1, b - 1):
        for divide in (t6.divmod_column, t6.divmod_bisect):
            q, r = divide(dec(a * b + remainder), dec(b))
            check((undec(q), undec(r)) == (a, remainder), f"деление с остатком {remainder}")


def run_main(mod, inputs):
    buf = io.StringIO()
    with patch("builtins.input", side_effect=inputs), redirect_stdout(buf):
        mod.main()
    return buf.getvalue()


def test_main_functions():
    check("-3" in run_main(t1, ["7", "10"]), "main t1: отрицательная разность")
    check("Ошибка ввода" in run_main(t1, ["abc", "1"]), "main t1: мусор")
    check("Ошибка ввода" in run_main(t1, ["", "1"]), "main t1: пусто")
    check("= 1010010011" in run_main(t2, ["0100011100", "0101110111"]), "main t2")
    check("Ошибка ввода" in run_main(t2, ["102", "1"]), "main t2: мусор")
    check("= 100000" in run_main(t3, ["99999", "1"]), "main t3")
    check("= 0" in run_main(t3, ["0", "0"]), "main t3: нули")
    check("A * B = 0" in run_main(t4, ["0", "123"]), "main t4: ноль")
    check("совпадают" in run_main(t5, ["2", "300"]), "main t5: генерация")
    check("совпадают" in run_main(t5, ["1", "123456789", "987654321"]), "main t5: вручную")
    check("Ошибка ввода" in run_main(t5, ["2", "0"]), "main t5: нулевая длина")
    check("Ошибка ввода" in run_main(t5, ["2", "abc"]), "main t5: длина не число")
    check("Ошибка ввода" in run_main(t5, ["2", "9" * 100]), "main t5: длина превышает размер списка")
    check("Нужно ввести 1 или 2" in run_main(t5, ["7"]), "main t5: неверный пункт меню")
    check("Остаток:  1435" in run_main(t6, ["1000000000000000000000", "12345"]), "main t6")
    check("деление на ноль" in run_main(t6, ["5", "0"]), "main t6: деление на ноль")
    check("деление на ноль" in run_main(t6, ["0", "0" * 6000]), "main t6: длинная запись нуля")
    check("Ошибка ввода" in run_main(t6, ["5", "x"]), "main t6: мусор")
    at_limit = "9" * t6.BISECT_LIMIT
    over_limit = at_limit + "9"
    check("результат совпал" in run_main(t6, [at_limit, at_limit]), "второй метод на пороге")
    check("Метод половинного деления пропущен" in run_main(t6, [over_limit, over_limit]), "сразу после порога")


def test_truncated_input():
    cases = [(task, data) for task in (t1, t2, t3, t4, t5, t6) for data in ("", "1\n")]
    cases += [(t5, "1\n7\n"), (t5, "2\n")]
    for task, data in cases:
        process = subprocess.run([sys.executable, "-B", task.__file__], input=data, text=True,
                                 capture_output=True, timeout=5)
        check(process.returncode == 0 and not process.stderr, f"{task.__name__}: обрыв {data!r}")
        check("ввод прерван" in process.stdout, f"{task.__name__}: сообщение при обрыве {data!r}")


def main():
    global checks
    checks = 0
    random.seed(12345)
    tests = [test_parsing, test_task1, test_task2, test_task3, test_addition_steps, test_multiplication,
             test_division, test_main_functions, test_truncated_input]
    for t in tests:
        t()
        print(f"OK  {t.__name__}")
    print(f"\nВсе тесты пройдены, проверок выполнено: {checks}")


if __name__ == "__main__":
    main()
