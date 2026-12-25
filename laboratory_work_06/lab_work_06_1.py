"""Лабораторная работа № 6, задание 1 (Вариант 29).

Файловая версия ЛР № 1 (задание 2): чтение значений аргумента a из файла
input_06_1.txt, расчёт z1(a) и z2(a) и запись таблицы в output_06_1.txt.
"""

from math import cos, exp, pi, sin
from pathlib import Path

EPS = 1e-12


def calc_z1(a: float) -> float:
    """Вычисляет значение функции z1(a) с проверкой ОДЗ."""
    sin_p = sin(pi / 4.0 + a)
    cos_p = cos(pi / 4.0 + a)
    cos_m = cos(pi / 4.0 - a)
    if abs(sin_p) < EPS or abs(cos_p) < EPS or abs(cos_m) < EPS:
        raise ValueError("cos(2a) = 0")
    ctg_p = cos_p / sin_p
    return (1.0 - 2.0 * (sin(a) ** 2)) / (2.0 * ctg_p * (cos_m ** 2)) + exp(a)


def calc_z2(a: float) -> float:
    """Вычисляет значение функции z2(a) = 1 + e^a."""
    return 1.0 + exp(a)


def process_file(input_path: Path, output_path: Path) -> None:
    """Читает аргументы a и сохраняет таблицу z1 и z2 в output_path."""
    lines = [
        "Результаты вычисления функций z1(a) и z2(a) (Вариант 29)",
        "+------------+--------------+--------------+",
        "|     a      |      z1      |      z2      |",
        "+------------+--------------+--------------+",
    ]

    with input_path.open("r", encoding="utf-8") as fin:
        for raw_line in fin:
            stripped = raw_line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            a = float(stripped)
            z2 = calc_z2(a)
            try:
                z1 = calc_z1(a)
                lines.append(f"| {a:10.4f} | {z1:12.4f} | {z2:12.4f} |")
            except ValueError:
                lines.append(f"| {a:10.4f} |   вне ОДЗ    | {z2:12.4f} |")

    lines.append("+------------+--------------+--------------+")
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    in_file = base_dir / "input_06_1.txt"
    out_file = base_dir / "output_06_1.txt"
    process_file(in_file, out_file)
    print(f"Обработка завершена. Результаты записаны в {out_file.name}.")


if __name__ == "__main__":
    main()
