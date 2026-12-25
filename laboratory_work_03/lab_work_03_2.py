"""Лабораторная работа № 3, задание 2 (Вариант 29).

Серия из 10 случайных выстрелов по мишени из ЛР № 2 (задание 2):
область между кривой y = 2 * cos(2x) и осью OX при x in [-2, 2].
"""

from math import cos
from random import uniform


def is_in_region(x: float, y: float) -> bool:
    """Проверяет попадание точки (x, y) в область варианта 29."""
    if not (-2.0 <= x <= 2.0):
        return False
    curve = 2.0 * cos(2.0 * x)
    return (0.0 <= y <= curve) or (curve <= y <= 0.0)


def main() -> None:
    """Генерирует 10 случайных выстрелов и выводит таблицу попаданий."""
    lines = [
        "Серия из 10 выстрелов по мишени (x in [-2, 2], y = 2*cos(2x)):",
        "+----+---------+---------+-----+",
        "|  № |    X    |    Y    | Res |",
        "+----+---------+---------+-----+",
    ]

    for shot in range(1, 11):
        x = uniform(-2.2, 2.2)
        y = uniform(-2.2, 2.2)
        res = "Yes" if is_in_region(x, y) else "No "
        lines.append(f"| {shot:2d} | {x:7.2f} | {y:7.2f} | {res} |")

    lines.append("+----+---------+---------+-----+")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
