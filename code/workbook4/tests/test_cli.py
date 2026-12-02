from pathlib import Path
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]
SORT_TASKS = (1, 2, 3, 4, 5, 6, 8, 9)


def run_task(number, data="", *args):
    return subprocess.run(
        [sys.executable, str(ROOT / f"task{number}.py"), *args],
        input=data, text=True, capture_output=True, timeout=30, cwd=ROOT.parent,
    )


@pytest.mark.parametrize("number", SORT_TASKS)
@pytest.mark.parametrize("data, expected", [
    ("\n", "\n"), ("  \t\n", "\n"), ("0", "0\n"),
    ("-42", "-42\n"), ("+5 0 -7 5 -0", "-7 0 0 5 5\n"),
    ("3 -1 2\t2 0  ", "-1 0 2 2 3\n"),
    ("3\n-1 2\t2\n0  ", "3\n"),
    ("9223372036854775808 -9223372036854775809 0",
     "-9223372036854775809 0 9223372036854775808\n"),
])
def test_cli_input(number, data, expected):
    result = run_task(number, data)
    assert result.returncode == 0, result.stderr
    assert result.stdout == expected
    if number != 8:
        assert result.stderr == ""


@pytest.mark.parametrize("number", SORT_TASKS)
def test_large_integers_within_python_default_limit(number):
    # Огромные числа в алгоритмах отдельно проверяются без строкового ввода.
    big = "9" * 1000
    result = run_task(number, f"{big} 0 -{big}")
    assert result.returncode == 0, result.stderr
    assert result.stdout == f"-{big} 0 {big}\n"


@pytest.mark.parametrize("number", SORT_TASKS)
@pytest.mark.parametrize("data", [
    "abc", "1 2.5", "1 nan", "1,2", "--1", "[]", "1e3", "\ufeff3 -1 2",
])
def test_invalid_input_raises_value_error(number, data):
    result = run_task(number, data)
    assert result.returncode == 1
    assert result.stdout == ""
    assert "ValueError" in result.stderr


@pytest.mark.parametrize("number", SORT_TASKS)
def test_no_input_raises_eof_error(number):
    result = run_task(number, "")
    assert result.returncode == 1
    assert result.stdout == ""
    assert "EOFError" in result.stderr


def test_imports_do_not_read_input_or_print():
    result = subprocess.run(
        [sys.executable, "-c", "import task1, task2, task3, task4, task5, task6, task7, task8, task9"],
        input="invalid", text=True, capture_output=True, timeout=10, cwd=ROOT,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout == result.stderr == ""


def test_task7_runs_all_six_functions_on_each_size():
    result = run_task(7, "", "--sizes", "0", "1", "32", "--repeat", "2", "--timeout", "10")
    assert result.returncode == 0, result.stderr
    for name in ("bubble_sort", "shaker_sort", "insertion_sort", "selection_sort", "shell_sort", "gnome_sort"):
        assert result.stdout.count(name) == 3
    assert "замер не завершён" not in result.stdout


@pytest.mark.parametrize("args", [
    ("--sizes", "-1"), ("--repeat", "0"), ("--timeout", "-1"),
    ("--timeout", "nan"), ("--timeout", "inf"), ("--sizes", "abc"),
])
def test_task7_rejects_bad_options(args):
    result = run_task(7, "", *args)
    assert result.returncode == 2
    assert "Traceback" not in result.stderr


def test_task8_benchmark_runs_both_algorithms():
    result = run_task(8, "", "--benchmark", "--size", "200", "--repeat", "3")
    assert result.returncode == 0, result.stderr
    assert "insertion_sort" in result.stdout
    assert "binary_insertion_sort" in result.stdout
    assert "Отношение времени" in result.stdout


@pytest.mark.parametrize("args", [("--size", "-1"), ("--repeat", "0")])
def test_task8_rejects_bad_options(args):
    result = run_task(8, "", "--benchmark", *args)
    assert result.returncode == 2
    assert "Traceback" not in result.stderr
