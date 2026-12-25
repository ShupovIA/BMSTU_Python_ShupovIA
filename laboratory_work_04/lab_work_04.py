"""Лабораторная работа № 4 (Вариант 29).

Координаты n точек заданы в одномерном массиве длины 2*n:
чётные индексы (0, 2, ...) — абсциссы x_i, нечётные (1, 3, ...) — ординаты y_i.
Без использования встроенных функций, скрывающих алгоритм (min, max, sort, sorted):
    1. Вычислить максимальное расстояние между ближайшими точками.
    2. Вывести координаты всех точек, попадающих в круг с центром (X0, Y0) и радиусом R.
    3. Упорядочить положение точек в массиве по возрастанию их ординат.
"""

from math import sqrt
from random import uniform


def create_points_array(points_count: int, low: float = -5.0, high: float = 5.0) -> list[float]:
    """Формирует одномерный массив длины 2*n из случайных координат точек."""
    coords: list[float] = []
    for _ in range(points_count * 2):
        coords.append(round(uniform(low, high), 2))
    return coords


def calc_distance(x1: float, y1: float, x2: float, y2: float) -> float:
    """Вычисляет евклидово расстояние между двумя точками."""
    return sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)


def max_nearest_distance(coords: list[float]) -> float:
    """Находит максимум среди расстояний от каждой точки до её ближайшего соседа."""
    count = len(coords) // 2
    max_dist = 0.0

    for i in range(count):
        xi, yi = coords[2 * i], coords[2 * i + 1]
        nearest: float | None = None
        for j in range(count):
            if i == j:
                continue
            d = calc_distance(xi, yi, coords[2 * j], coords[2 * j + 1])
            if nearest is None or d < nearest:
                nearest = d
        if nearest is not None and (i == 0 or nearest > max_dist):
            max_dist = nearest

    return max_dist


def find_points_in_circle(
    coords: list[float],
    x0: float,
    y0: float,
    radius: float,
) -> list[tuple[float, float]]:
    """Возвращает список точек (x, y), попадающих в круг (X0, Y0, R)."""
    count = len(coords) // 2
    r_sq = radius ** 2
    inside: list[tuple[float, float]] = []

    for i in range(count):
        x, y = coords[2 * i], coords[2 * i + 1]
        if (x - x0) ** 2 + (y - y0) ** 2 <= r_sq:
            inside.append((x, y))

    return inside


def sort_points_by_ordinate(coords: list[float]) -> list[float]:
    """Упорядочивает точки в копии одномерного массива по возрастанию ординат (вставками)."""
    result = coords[:]
    count = len(result) // 2

    for i in range(1, count):
        key_x = result[2 * i]
        key_y = result[2 * i + 1]
        j = i - 1
        while j >= 0 and result[2 * j + 1] > key_y:
            result[2 * (j + 1)] = result[2 * j]
            result[2 * (j + 1) + 1] = result[2 * j + 1]
            j -= 1
        result[2 * (j + 1)] = key_x
        result[2 * (j + 1) + 1] = key_y

    return result


def format_points(coords: list[float]) -> str:
    """Форматирует одномерный массив координат в читаемый список пар (x, y)."""
    count = len(coords) // 2
    parts = [f"({coords[2 * i]:6.2f}, {coords[2 * i + 1]:6.2f})" for i in range(count)]
    return "  ".join(parts)


def main() -> None:
    """Запрашивает количество точек и параметры круга, выводит все результаты."""
    n = int(input("Введите количество точек n (2 <= n <= 15): "))
    if n < 2:
        n = 2
    elif n > 15:
        n = 15

    x0 = float(input("Введите абсциссу центра круга X0 = "))
    y0 = float(input("Введите ординату центра круга Y0 = "))
    radius = float(input("Введите радиус круга R (> 0) = "))
    if radius < 0.0:
        print("Ошибка: радиус R должен быть неотрицательным.")
        return

    coords = create_points_array(n)
    max_near = max_nearest_distance(coords)
    in_circle = find_points_in_circle(coords, x0, y0, radius)
    sorted_coords = sort_points_by_ordinate(coords)

    lines = [
        f"Исходные точки (n = {n}, длина массива = {len(coords)}):",
        format_points(coords),
        f"1. Максимальное расстояние между ближайшими точками: {max_near:.4f}",
        f"2. Точки в круге с центром ({x0:.2f}, {y0:.2f}) и радиусом R = {radius:.2f}:",
    ]
    if in_circle:
        lines.append("   " + "  ".join(f"({x:6.2f}, {y:6.2f})" for x, y in in_circle))
    else:
        lines.append("   Точек внутри круга нет.")

    lines.extend([
        "3. Точки, упорядоченные по возрастанию ординат:",
        format_points(sorted_coords),
    ])
    print("\n".join(lines))


if __name__ == "__main__":
    main()
