"""Лабораторная работа № 5 (Вариант 29).

Вычисление матричной экспоненты e^A для квадратной матрицы A путём
суммирования первых n членов ряда на чистом Python (вложенные списки,
без глобальных переменных и сторонних библиотек):
    e^A = I + A + (1/2!) * A^2 + (1/3!) * A^3 + ... + (1/(n-1)!) * A^(n-1).
"""

from random import uniform


def create_matrix(size: int, low: float = -1.0, high: float = 1.0) -> list[list[float]]:
    """Генерирует квадратную матрицу size x size из случайных вещественных чисел."""
    matrix: list[list[float]] = []
    for _ in range(size):
        row: list[float] = []
        for _ in range(size):
            row.append(round(uniform(low, high), 2))
        matrix.append(row)
    return matrix


def identity_matrix(size: int) -> list[list[float]]:
    """Создаёт единичную матрицу I размера size x size."""
    result: list[list[float]] = []
    for i in range(size):
        row: list[float] = []
        for j in range(size):
            row.append(1.0 if i == j else 0.0)
        result.append(row)
    return result


def add_matrices(
    mat_a: list[list[float]],
    mat_b: list[list[float]],
) -> list[list[float]]:
    """Вычисляет поэлементную сумму двух квадратных матриц одинакового размера."""
    size = len(mat_a)
    result: list[list[float]] = []
    for i in range(size):
        row: list[float] = []
        for j in range(size):
            row.append(mat_a[i][j] + mat_b[i][j])
        result.append(row)
    return result


def scale_matrix(mat: list[list[float]], factor: float) -> list[list[float]]:
    """Умножает матрицу на действительное число factor."""
    size = len(mat)
    result: list[list[float]] = []
    for i in range(size):
        row: list[float] = []
        for j in range(size):
            row.append(mat[i][j] * factor)
        result.append(row)
    return result


def multiply_matrices(
    mat_a: list[list[float]],
    mat_b: list[list[float]],
) -> list[list[float]]:
    """Вычисляет произведение двух квадратных матриц C = A * B."""
    size = len(mat_a)
    result: list[list[float]] = []
    for i in range(size):
        row: list[float] = []
        for k in range(size):
            cell_sum = 0.0
            for j in range(size):
                cell_sum += mat_a[i][j] * mat_b[j][k]
            row.append(cell_sum)
        result.append(row)
    return result


def matrix_exponential(mat_a: list[list[float]], terms_count: int) -> list[list[float]]:
    """Вычисляет матричную экспоненту e^A суммированием первых terms_count членов ряда."""
    size = len(mat_a)
    total = identity_matrix(size)
    term = identity_matrix(size)

    for k in range(1, terms_count):
        term = multiply_matrices(term, mat_a)
        term = scale_matrix(term, 1.0 / k)
        total = add_matrices(total, term)

    return total


def format_matrix(mat: list[list[float]], precision: int = 4) -> str:
    """Форматирует вещественную матрицу в выровненную таблицу."""
    lines: list[str] = []
    for row in mat:
        lines.append(" ".join(f"{val:10.{precision}f}" for val in row))
    return "\n".join(lines)


def main() -> None:
    """Запрашивает размер матрицы M и число членов ряда n, выводит A и e^A."""
    size = int(input("Введите размер квадратной матрицы M (2 <= M <= 8): "))
    if size < 2:
        size = 2
    elif size > 8:
        size = 8

    terms_count = int(input("Введите количество членов ряда n (n >= 1): "))
    if terms_count < 1:
        print("Ошибка: количество членов ряда n должно быть не меньше 1.")
        return

    mat_a = create_matrix(size)
    exp_a = matrix_exponential(mat_a, terms_count)

    output = "\n".join([
        f"Исходная матрица A ({size} x {size}):",
        format_matrix(mat_a, precision=2),
        "",
        f"Матричная экспонента e^A (сумма первых {terms_count} членов ряда):",
        format_matrix(exp_a, precision=4),
    ])
    print(output)


if __name__ == "__main__":
    main()
