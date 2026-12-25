"""Лабораторная работа № 2, задание 1 (Вариант 29).

Вычисление значения кусочно-заданной функции y = f(x), заданной графиком:
    x < -3:        y = x + 3
    -3 <= x < 1:   y = 3^x
    1 <= x < 5:    y = 3 - sqrt(4 - (x - 3)^2)
    x >= 5:        y = -1.5 * x + 10.5
"""

from math import sqrt


def calc_function(x: float) -> float:
    """Возвращает значение кусочной функции y(x) на всей числовой прямой."""
    if x < -3.0:
        return x + 3.0
    if x < 1.0:
        return 3.0 ** x
    if x < 5.0:
        return 3.0 - sqrt(max(0.0, 4.0 - (x - 3.0) ** 2))
    return -1.5 * x + 10.5


def main() -> None:
    """Считывает аргумент x и выводит значение функции y(x)."""
    x = float(input("Введите значение X = "))
    y = calc_function(x)
    print(f"X = {x:.2f} Y = {y:.2f}")


if __name__ == "__main__":
    main()
