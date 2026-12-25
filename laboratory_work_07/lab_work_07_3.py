"""Лабораторная работа № 7, задание 3 (Вариант 29).

Построение графика функции (1 + x)^(-5), вычисляемой через биномиальный ряд
Тейлора с точностью 1e-3 на интервале [-0.35, 0.75] (|x| < 1), в модуле turtle.
"""

import turtle as tr

EPS = 1e-3
MAX_ITER = 10000


def calc_series(x: float, eps: float = EPS) -> float:
    """Вычисляет (1 + x)^(-5) суммированием ряда Тейлора с точностью eps."""
    term = 1.0
    total = term
    n = 0
    while n < MAX_ITER:
        n += 1
        term *= -((n + 4) / n) * x
        total += term
        if abs(term) < eps:
            break
    return total


def setup_window(
    x_bounds: tuple[float, float],
    y_bounds: tuple[float, float],
    title: str,
) -> None:
    """Адаптивная настройка окна turtle под размер экрана."""
    screen = tr.Screen()
    root = screen.getcanvas().winfo_toplevel()
    max_w = int(root.winfo_screenwidth() * 0.72)
    max_h = int(root.winfo_screenheight() * 0.72)
    tr.setup(width=max_w, height=max_h)
    tr.reset()
    tr.setworldcoordinates(x_bounds[0], y_bounds[0], x_bounds[1], y_bounds[1])
    tr.title(title)
    tr.hideturtle()
    tr.tracer(0, 0)


def draw_axes(x_bounds: tuple[float, float], y_bounds: tuple[float, float]) -> None:
    """Рисует координатные оси, деления и стрелки."""
    tr.color("navy")
    tr.width(2)
    tr.up()
    tr.goto(x_bounds[0], 0.0)
    tr.down()
    tr.goto(x_bounds[1], 0.0)
    tr.goto(x_bounds[1] - 0.04, 0.25)
    tr.up()
    tr.goto(x_bounds[1], 0.0)
    tr.down()
    tr.goto(x_bounds[1] - 0.04, -0.25)

    tr.up()
    tr.goto(0.0, y_bounds[0])
    tr.down()
    tr.goto(0.0, y_bounds[1])
    tr.goto(-0.02, y_bounds[1] - 0.35)
    tr.up()
    tr.goto(0.0, y_bounds[1])
    tr.down()
    tr.goto(0.02, y_bounds[1] - 0.35)
    tr.up()

    tr.goto(x_bounds[1] - 0.05, 0.45)
    tr.write("X", font=("Arial", 12, "bold"))
    tr.goto(0.04, y_bounds[1] - 0.5)
    tr.write("Y", font=("Arial", 12, "bold"))

    for xv in (-0.4, -0.2, 0.2, 0.4, 0.6, 0.8):
        tr.goto(xv, -0.15)
        tr.down()
        tr.goto(xv, 0.15)
        tr.up()
        tr.goto(xv, -0.65)
        tr.write(f"{xv:.1f}", align="center", font=("Arial", 9, "normal"))

    for yv in (2, 4, 6, 8):
        tr.goto(-0.015, yv)
        tr.down()
        tr.goto(0.015, yv)
        tr.up()
        tr.goto(-0.04, yv - 0.15)
        tr.write(str(yv), align="right", font=("Arial", 9, "normal"))


def draw_series_graph(x_min: float, x_max: float, steps: int = 600) -> None:
    """Строит плавный график ряда (1 + x)^(-5) на отрезке [x_min, x_max]."""
    tr.color("crimson")
    tr.width(3)
    dx = (x_max - x_min) / steps
    tr.up()
    for i in range(steps + 1):
        x = x_min + i * dx
        y = calc_series(x, EPS)
        tr.goto(x, y)
        if i == 0:
            tr.down()
    tr.up()


def main() -> None:
    x_bounds = (-0.5, 0.9)
    y_bounds = (-1.0, 9.8)
    setup_window(x_bounds, y_bounds, "ЛР № 7, задание 3 — График (1 + x)^(-5) (eps = 1e-3)")
    draw_axes(x_bounds, y_bounds)
    tr.goto(-0.46, 9.0)
    tr.write("Вариант 29: y = (1 + x)^(-5) через ряд Тейлора, eps = 1e-3", font=("Arial", 12, "bold"))
    draw_series_graph(-0.35, 0.75)
    tr.update()
    tr.mainloop()


if __name__ == "__main__":
    main()
