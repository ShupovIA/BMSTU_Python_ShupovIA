"""Лабораторная работа № 6, задание 3 (Вариант 29).

Файловая версия ЛР № 5: чтение числа слагаемых n и квадратной матрицы A из файла
input_06_3.txt, вычисление матричной экспоненты e^A на чистом Python (без numpy
и глобальных переменных) и запись результата в output_06_3.txt.
"""

from pathlib import Path


def read_matrix_task(input_path: Path) -> tuple[int, list[list[float]]]:
    """Читает количество слагаемых n (первая строка) и квадратную матрицу A."""
    lines: list[str] = []
    with input_path.open("r", encoding="utf-8") as fin:
        for line in fin:
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            lines.append(stripped)

    terms_count = int(lines[0])
    matrix = [[float(tok) for tok in row.split()] for row in lines[1:]]
    return terms_count, matrix


def identity_matrix(size: int) -> list[list[float]]:
    return [[1.0 if i == j else 0.0 for j in range(size)] for i in range(size)]


def add_matrices(mat_a: list[list[float]], mat_b: list[list[float]]) -> list[list[float]]:
    size = len(mat_a)
    return [[mat_a[i][j] + mat_b[i][j] for j in range(size)] for i in range(size)]


def scale_matrix(mat: list[list[float]], factor: float) -> list[list[float]]:
    size = len(mat)
    return [[mat[i][j] * factor for j in range(size)] for i in range(size)]


def multiply_matrices(
    mat_a: list[list[float]],
    mat_b: list[list[float]],
) -> list[list[float]]:
    size = len(mat_a)
    result: list[list[float]] = []
    for i in range(size):
        row: list[float] = []
        for k in range(size):
            acc = 0.0
            for j in range(size):
                acc += mat_a[i][j] * mat_b[j][k]
            row.append(acc)
        result.append(row)
    return result


def matrix_exponential(mat_a: list[list[float]], terms_count: int) -> list[list[float]]:
    size = len(mat_a)
    total = identity_matrix(size)
    term = identity_matrix(size)
    for k in range(1, terms_count):
        term = scale_matrix(multiply_matrices(term, mat_a), 1.0 / k)
        total = add_matrices(total, term)
    return total


def format_matrix(mat: list[list[float]], precision: int = 4) -> str:
    return "\n".join(" ".join(f"{val:10.{precision}f}" for val in row) for row in mat)


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    in_file = base_dir / "input_06_3.txt"
    out_file = base_dir / "output_06_3.txt"

    terms_count, mat_a = read_matrix_task(in_file)
    size = len(mat_a)
    if size < 2 or any(len(row) != size for row in mat_a) or terms_count < 1:
        out_file.write_text("Ошибка формата входной матрицы или n.\n", encoding="utf-8")
        return

    exp_a = matrix_exponential(mat_a, terms_count)
    text = "\n".join([
        f"Матричная экспонента e^A (Вариант 29, размер {size}x{size}, n = {terms_count})",
        "Исходная матрица A:",
        format_matrix(mat_a, precision=2),
        "",
        f"Результат e^A (первые {terms_count} членов ряда):",
        format_matrix(exp_a, precision=4),
    ])
    out_file.write_text(text + "\n", encoding="utf-8")
    print(f"Обработка завершена. Результаты записаны в {out_file.name}.")


if __name__ == "__main__":
    main()
