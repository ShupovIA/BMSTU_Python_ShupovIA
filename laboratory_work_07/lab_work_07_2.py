"""Лабораторная работа № 7, задание 2 (Вариант 29).

Визуализация области из ЛР № 3 (задание 2) методом Монте-Карло (10 000 точек)
в модуле turtle: область между y = 2 * cos(2x) и y = 0 при x in [-2, 2].
Точная аналитическая площадь: S = 4 - 2 * sin(4) ≈ 5.5136.
"""

from math import cos, sin
from random import uniform
import turtle as tr


def is_in_region(x: float, y: float) -> bool:
    """Проверяет попадание точки (x, y) в область варианта 29."""
    if not (-2.0 <= x <= 2.0):
        return False
    curve = 2.0 * cos(2.0 * x)
    return (0.0 <= y <= curve) or (curve <= y <= 0.0)


def setup_square_window(bound: float, title: str) -> None:
    """Настраивает квадратное окно turtle адаптивно под экран."""
    screen = tr.Screen()
    root = screen.getcanvas().winfo_toplevel()
    side = int(min(root.winfo_screenwidth(), root.winfo_screenheight()) * 0.72)
    tr.setup(width=side, height=side)
    tr.reset()
    tr.setworldcoordinates(-bound, -bound, bound, bound)
    tr.title(title)
    tr.hideturtle()
    tr.tracer(0, 0)


def draw_axes(bound: float) -> None:
    """Отрисовывает координатные оси, засечки -2..2 и стрелки."""
    tr.color("navy")
    tr.width(2)
    tr.up()
    tr.goto(-bound * 0.92, 0.0)
    tr.down()
    tr.goto(bound * 0.92, 0.0)
    tr.goto(bound * 0.87, bound * 0.03)
    tr.up()
    tr.goto(bound * 0.92, 0.0)
    tr.down()
    tr.goto(bound * 0.87, -bound * 0.03)

    tr.up()
    tr.goto(0.0, -bound * 0.92)
    tr.down()
    tr.goto(0.0, bound * 0.92)
    tr.goto(-bound * 0.03, bound * 0.87)
    tr.up()
    tr.goto(0.0, bound * 0.92)
    tr.down()
    tr.goto(bound * 0.03, bound * 0.87)
    tr.up()

    tr.goto(bound * 0.88, bound * 0.05)
    tr.write("X", font=("Arial", 12, "bold"))
    tr.goto(bound * 0.05, bound * 0.87)
    tr.write("Y", font=("Arial", 12, "bold"))

    for v in (-2, -1, 1, 2):
        tr.goto(v, -bound * 0.07)
        tr.write(str(v), align="center", font=("Arial", 10, "normal"))
        tr.goto(bound * 0.04, v)
        tr.write(str(v), align="left", font=("Arial", 10, "normal"))


def main() -> None:
    """Генерирует 10 000 случайных точек, оценивает площадь и погрешность."""
    n_total = 10000
    bound = 2.6
    setup_square_window(bound, "ЛР № 7, задание 2 — Метод Монте-Карло (Вариант 29)")

    n_hit = 0
    tr.up()
    for _ in range(n_total):
        x = uniform(-2.0, 2.0)
        y = uniform(-2.0, 2.0)
        tr.goto(x, y)
        if is_in_region(x, y):
            tr.dot(4, "forestgreen")
            n_hit += 1
        else:
            tr.dot(4, "lightskyblue")

    draw_axes(bound)

    s_rect = 16.0  # [-2, 2] x [-2, 2]
    s_mc = s_rect * (n_hit / n_total)
    s_exact = 4.0 - 2.0 * sin(4.0)
    rel_err = abs(s_mc - s_exact) / s_exact * 100.0

    info = (
        f"N = {n_total}, Nf = {n_hit} | "
        f"S_мк = {s_mc:.4f}, S_точн = {s_exact:.4f}, Погрешность = {rel_err:.2f}%"
    )
    tr.color("black")
    tr.goto(-bound * 0.92, bound * 0.90)
    tr.write(info, font=("Arial", 10, "bold"))
    print(info)

    tr.update()
    tr.mainloop()


if __name__ == "__main__":
    main()
