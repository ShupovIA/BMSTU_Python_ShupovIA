"""Лабораторная работа № 3, задание 1 (Вариант 29).

Табулирование кусочно-заданной функции из ЛР № 2 (задание 1)
на интервале [Xbeg, Xend] с шагом Dx в цикле while.
"""

from math import sqrt

EPS = 1e-9


def calc_function(x: float) -> float:
    """Вычисляет значение функции y(x) для варианта 29."""
    if x < -3.0 - EPS:
        return x + 3.0
    if x < 1.0 - EPS:
        return 3.0 ** x
    if x < 5.0 - EPS:
        return 3.0 - sqrt(max(0.0, 4.0 - (x - 3.0) ** 2))
    return -1.5 * x + 10.5


def main() -> None:
    """Запрашивает параметры табулирования и выводит таблицу значений."""
    x_beg = float(input("Введите Xbeg = "))
    x_end = float(input("Введите Xend = "))
    dx = float(input("Введите Dx = "))

    if dx <= 0.0 or x_beg > x_end:
        print("Ошибка: должны выполняться условия Dx > 0 и Xbeg <= Xend.")
        return

    lines = [
        f"Xbeg = {x_beg:7.2f}  Xend = {x_end:7.2f}  Dx = {dx:7.2f}",
        "+---------+----------+",
        "|    X    |    Y     |",
        "+---------+----------+",
    ]

    xt = x_beg
    while xt <= x_end + EPS:
        y = calc_function(xt)
        lines.append(f"| {xt:7.2f} | {y:8.2f} |")
        xt += dx

    lines.append("+---------+----------+")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
