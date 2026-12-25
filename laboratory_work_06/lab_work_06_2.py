"""Лабораторная работа № 6, задание 2 (Вариант 29).

Файловая версия ЛР № 4: чтение параметров круга (X0, Y0, R) и одномерного массива
координат n точек из input_06_2.txt, обработка без встроенных функций min/max/sort
и запись результатов в output_06_2.txt.
"""

from math import sqrt
from pathlib import Path


def read_input_data(input_path: Path) -> tuple[float, float, float, list[float]]:
    """Читает (X0, Y0, R) из первой строки данных и массив координат из остальных."""
    data_lines: list[str] = []
    with input_path.open("r", encoding="utf-8") as fin:
        for line in fin:
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            data_lines.append(stripped)

    x0_s, y0_s, r_s = data_lines[0].split()
    coords: list[float] = []
    for line in data_lines[1:]:
        for tok in line.split():
            coords.append(float(tok))
    return float(x0_s), float(y0_s), float(r_s), coords


def calc_distance(x1: float, y1: float, x2: float, y2: float) -> float:
    return sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)


def max_nearest_distance(coords: list[float]) -> float:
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
    count = len(coords) // 2
    r_sq = radius ** 2
    inside: list[tuple[float, float]] = []
    for i in range(count):
        x, y = coords[2 * i], coords[2 * i + 1]
        if (x - x0) ** 2 + (y - y0) ** 2 <= r_sq:
            inside.append((x, y))
    return inside


def sort_points_by_ordinate(coords: list[float]) -> list[float]:
    result = coords[:]
    count = len(result) // 2
    for i in range(1, count):
        key_x, key_y = result[2 * i], result[2 * i + 1]
        j = i - 1
        while j >= 0 and result[2 * j + 1] > key_y:
            result[2 * (j + 1)] = result[2 * j]
            result[2 * (j + 1) + 1] = result[2 * j + 1]
            j -= 1
        result[2 * (j + 1)] = key_x
        result[2 * (j + 1) + 1] = key_y
    return result


def format_points(coords: list[float]) -> str:
    count = len(coords) // 2
    return "  ".join(f"({coords[2 * i]:6.2f}, {coords[2 * i + 1]:6.2f})" for i in range(count))


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    in_file = base_dir / "input_06_2.txt"
    out_file = base_dir / "output_06_2.txt"

    x0, y0, radius, coords = read_input_data(in_file)
    if len(coords) < 4 or len(coords) % 2 != 0:
        out_file.write_text("Ошибка: ожидается чётное число координат (>= 4).\n", encoding="utf-8")
        return

    max_near = max_nearest_distance(coords)
    inside = find_points_in_circle(coords, x0, y0, radius)
    sorted_coords = sort_points_by_ordinate(coords)

    lines = [
        f"Результаты обработки массива координат точек (Вариант 29, n = {len(coords) // 2})",
        "Исходные точки:",
        format_points(coords),
        f"1. Максимальное расстояние между ближайшими точками: {max_near:.4f}",
        f"2. Точки в круге центр=({x0:.2f}, {y0:.2f}), R={radius:.2f}:",
        "   " + ("  ".join(f"({x:6.2f}, {y:6.2f})" for x, y in inside) if inside else "нет"),
        "3. Точки, упорядоченные по возрастанию ординат:",
        format_points(sorted_coords),
    ]
    out_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Обработка завершена. Результаты записаны в {out_file.name}.")


if __name__ == "__main__":
    main()
