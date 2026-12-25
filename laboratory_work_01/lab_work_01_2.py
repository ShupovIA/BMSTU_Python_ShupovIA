"""Лабораторная работа № 1, задание 2 (Вариант 29).

Вычисление значений эквивалентных выражений:
    z1 = (1 - 2 * sin(a)^2) / (2 * ctg(pi/4 + a) * cos(pi/4 - a)^2) + e^a
    z2 = 1 + e^a
"""

from math import cos, exp, pi, sin

EPS = 1e-12


def calc_z1(a: float) -> float:
    """Вычисляет значение функции z1(a) с проверкой ОДЗ (cos(2a) != 0)."""
    sin_p = sin(pi / 4.0 + a)
    cos_p = cos(pi / 4.0 + a)
    cos_m = cos(pi / 4.0 - a)
    if abs(sin_p) < EPS or abs(cos_p) < EPS or abs(cos_m) < EPS:
        raise ValueError("Аргумент вне ОДЗ z1: деление на ноль (a = pi/4 + pi*k/2).")
    ctg_p = cos_p / sin_p
    numerator = 1.0 - 2.0 * (sin(a) ** 2)
    denominator = 2.0 * ctg_p * (cos_m ** 2)
    return numerator / denominator + exp(a)


def calc_z2(a: float) -> float:
    """Вычисляет значение функции z2(a) = 1 + e^a."""
    return 1.0 + exp(a)


def main() -> None:
    """Запрашивает аргумент a и выводит результаты z1 и z2."""
    try:
        a = float(input("Введите значение аргумента a (в радианах): "))
        z1 = calc_z1(a)
        z2 = calc_z2(a)
        print(f"a = {a:.2f}; z1 = {z1:.4f}; z2 = {z2:.4f}")
    except ValueError as err:
        print(f"Ошибка: {err}")


if __name__ == "__main__":
    main()
