from collections.abc import Iterable, Iterator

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
    # младший разряд лежит первым
    return [ord(ch) - 48 for ch in reversed(s)]


def to_string(digits: list[int]) -> str:
    return "".join(map(str, reversed(digits)))


def normalize(d: list[int]) -> list[int]:
    while len(d) > 1 and d[-1] == 0:
        d.pop()
    return d


def _pad_operands(a: list[int], b: list[int]) -> tuple[list[int], list[int]]:
    # оставляем место для переноса из старшего разряда
    width = max(len(a), len(b)) + 1
    return a + [0] * (width - len(a)), b + [0] * (width - len(b))


def _addition_steps(x: list[int], y: list[int]) -> Iterator[tuple[list[int], list[int]]]:
    width = len(x)
    while True:
        partial = [0] * width
        carry = [0] * width
        for k in range(width):
            s = x[k] + y[k]
            partial[k] = s % 10
            if s >= 10:  # сумма двух цифр максимум 18, один десяток переноситься
                if k + 1 == width:
                    raise AssertionError("переполнение ширины")
                carry[k + 1] = 1
        yield partial, carry
        if not any(carry):  # без переносов сумма готова
            return
        x, y = partial, carry


def fast_add_decimal(a: list[int], b: list[int]):
    a_pad, b_pad = _pad_operands(a, b)
    # возвращаются все пары «сумма, переносы» вместе с итогом
    steps = list(_addition_steps(a_pad, b_pad))
    return a_pad, b_pad, steps, normalize(steps[-1][0][:])


def print_steps(
    a_pad: list[int], b_pad: list[int], steps: Iterable[tuple[list[int], list[int]]]
) -> tuple[int, list[int]]:
    label_width = len(f"Перенос {len(a_pad)}")

    def row(label: str, digits: list[int]) -> None:
        print(f"{label:<{label_width}} " + " ".join(map(str, reversed(digits))))

    row("A", a_pad)
    row("B", b_pad)
    count, partial = 0, [0]
    for count, (partial, carry) in enumerate(steps, 1):
        print()
        row(f"Сумма {count}", partial)
        row(f"Перенос {count}", carry)
    return count, normalize(partial[:])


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
    a_pad, b_pad = _pad_operands(a, b)
    # каждый шаг печатаеться сразу, чтобы не хранить всю таблицу
    count, result = print_steps(a_pad, b_pad, _addition_steps(a_pad, b_pad))
    print()
    print(f"Шагов: {count}")
    print(f"{to_string(a)} + {to_string(b)} = {to_string(result)}")


if __name__ == "__main__":
    main()
