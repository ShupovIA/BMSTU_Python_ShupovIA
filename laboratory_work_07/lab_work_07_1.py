"""Лабораторная работа № 7, задание 1 (Вариант 29).

Построение графика кусочно-заданной функции из ЛР № 3 (задание 1)
средствами модуля turtle с адаптивным масштабированием под экран:
    x < -3:        y = x + 3
    -3 <= x < 1:   y = 3^x
    1 <= x < 5:    y = 3 - sqrt(4 - (x - 3)^2)
    x >= 5:        y = -1.5 * x + 10.5
"""

from math import sqrt
import turtle as tr


def calc_function(x: float) -> float:
    """Вычисляет значение кусочной функции варианта 29."""
    if x < -3.0:
        return x + 3.0
    if x < 1.0:
        return 3.0 ** x
    if x < 5.0:
        return 3.0 - sqrt(max(0.0, 4.0 - (x - 3.0) ** 2))
    return -1.5 * x + 10.5


def setup_window(
    x_bounds: tuple[float, float],
    y_bounds: tuple[float, float],
    title: str,
) -> None:
    """Адаптивно настраивает окно turtle пропорционально осям и экрану."""
    screen = tr.Screen()
    root = screen.getcanvas().winfo_toplevel()
    max_w = int(root.winfo_screenwidth() * 0.75)
    max_h = int(root.winfo_screenheight() * 0.75)

    aspect = (x_bounds[1] - x_bounds[0]) / (y_bounds[1] - y_bounds[0])
    win_w = max_w
    win_h = int(win_w / aspect)
    if win_h > max_h:
        win_h = max_h
        win_w = int(win_h * aspect)

    tr.setup(width=win_w, height=win_h)
    tr.reset()
    tr.setworldcoordinates(x_bounds[0], y_bounds[0], x_bounds[1], y_bounds[1])
    tr.title(title)
    tr.hideturtle()
    tr.tracer(0, 0)


def draw_axes(x_bounds: tuple[float, float], y_bounds: tuple[float, float]) -> None:
    """Отрисовывает оси X и Y, засечки, числовые подписи и стрелки."""
    tr.color("navy")
    tr.width(2)
    # Ось X
    tr.up()
    tr.goto(x_bounds[0], 0.0)
    tr.down()
    tr.goto(x_bounds[1], 0.0)
    tr.goto(x_bounds[1] - 0.3, 0.18)
    tr.up()
    tr.goto(x_bounds[1], 0.0)
    tr.down()
    tr.goto(x_bounds[1] - 0.3, -0.18)
    # Ось Y
    tr.up()
    tr.goto(0.0, y_bounds[0])
    tr.down()
    tr.goto(0.0, y_bounds[1])
    tr.goto(-0.18, y_bounds[1] - 0.25)
    tr.up()
    tr.goto(0.0, y_bounds[1])
    tr.down()
    tr.goto(0.18, y_bounds[1] - 0.25)
    tr.up()

    tr.goto(x_bounds[1] - 0.3, 0.35)
    tr.write("X", font=("Arial", 12, "bold"))
    tr.goto(0.3, y_bounds[1] - 0.4)
    tr.write("Y", font=("Arial", 12, "bold"))

    for xv in range(-6, 9):
        if xv == 0:
            continue
        tr.goto(xv, -0.12)
        tr.down()
        tr.goto(xv, 0.12)
        tr.up()
        tr.goto(xv, -0.5)
        tr.write(str(xv), align="center", font=("Arial", 9, "normal"))

    for yv in range(-3, 4):
        if yv == 0:
            continue
        tr.goto(-0.12, yv)
        tr.down()
        tr.goto(0.12, yv)
        tr.up()
        tr.goto(-0.35, yv - 0.14)
        tr.write(str(yv), align="right", font=("Arial", 9, "normal"))


def draw_function(x_min: float, x_max: float, steps: int = 1600) -> None:
    """Строит плавный график кусочной функции на отрезке [x_min, x_max]."""
    tr.color("darkgreen")
    tr.width(3)
    dx = (x_max - x_min) / steps
    tr.up()
    for i in range(steps + 1):
        x = x_min + i * dx
        y = calc_function(x)
        tr.goto(x, y)
        if i == 0:
            tr.down()
    tr.up()


def main() -> None:
    x_bounds = (-7.0, 9.0)
    y_bounds = (-4.0, 4.5)
    setup_window(x_bounds, y_bounds, "ЛР № 7, задание 1 (Вариант 29)")
    draw_axes(x_bounds, y_bounds)
    tr.goto(-6.5, 3.8)
    tr.write("Вариант 29: кусочно-заданная функция y = f(x)", font=("Arial", 13, "bold"))
    draw_function(-6.0, 8.0)
    tr.update()
    tr.mainloop()


if __name__ == "__main__":
    main()
