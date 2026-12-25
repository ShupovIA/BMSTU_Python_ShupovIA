"""Лабораторная работа № 3, задание 3 (Вариант 29).

Табулирование функции (1 + x)^(-5) через разложение в биномиальный ряд Тейлора:
    (1 + x)^(-5) = sum_{n=0}^{inf} (-1)^n * C(n + 4, 4) * x^n,   |x| < 1
с заданной точностью Eps.
"""

EPS_STEP = 1e-9
MAX_ITER = 10000


def calc_series(x: float, eps: float) -> tuple[float, int]:
    """Вычисляет сумму ряда Тейлора для (1 + x)^(-5) и число слагаемых."""
    term = 1.0
    total = term
    n = 0
    while n < MAX_ITER:
        n += 1
        term *= -((n + 4) / n) * x
        total += term
        if abs(term) < eps:
            break
    return total, n + 1


def main() -> None:
    """Запрашивает параметры табулирования в (-1, 1) и выводит таблицу X, Y, N."""
    x_beg = float(input("Введите Xbeg (-1 < Xbeg < 1) = "))
    x_end = float(input("Введите Xend (-1 < Xend < 1) = "))
    dx = float(input("Введите Dx (> 0) = "))
    eps = float(input("Введите Eps (> 0) = "))

    if (
        dx <= 0.0
        or eps <= 0.0
        or x_beg > x_end
        or not (-1.0 < x_beg < 1.0)
        or not (-1.0 < x_end < 1.0)
    ):
        print("Ошибка: требуются -1 < Xbeg <= Xend < 1, Dx > 0 и Eps > 0.")
        return

    lines = [
        f"Xbeg = {x_beg:6.2f}  Xend = {x_end:6.2f}  Dx = {dx:6.2f}  Eps = {eps:g}",
        "+---------+-----------+-----+",
        "|    X    |     Y     |  N  |",
        "+---------+-----------+-----+",
    ]

    xt = x_beg
    while xt <= x_end + EPS_STEP:
        y_val, count = calc_series(xt, eps)
        lines.append(f"| {xt:7.2f} | {y_val:9.4f} | {count:3d} |")
        xt += dx

    lines.append("+---------+-----------+-----+")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
