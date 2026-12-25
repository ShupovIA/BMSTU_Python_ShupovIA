"""main.py — демонстрация, профилирование (вариант 29), бенчмарк и REPL (ЛР № 12)."""

from time import perf_counter

from compiler import Compiler
from disasm import disasm, format_profile_report
from lexer_parser import eval_program, parse, tokenize
from vm import ProfileStats, run


def run_benchmark(iterations: int = 5000, repeats: int = 3) -> None:
    """Сравнивает время исполнения 3 исполнителей: CPython, AST-интерпретатор и ВМ."""
    source = (
        f"s = 0; i = 0; "
        f"while i < {iterations} {{ s = s + i * 2 - 1; i = i + 1; }}"
    )
    stmts = parse(tokenize(source))
    compiler = Compiler()
    compiler.compile_program(stmts)

    def cpython_fn() -> int:
        s = 0
        i = 0
        while i < iterations:
            s = s + i * 2 - 1
            i = i + 1
        return s

    t_py: list[float] = []
    t_ast: list[float] = []
    t_vm: list[float] = []

    for _ in range(repeats):
        t0 = perf_counter()
        cpython_fn()
        t_py.append((perf_counter() - t0) * 1000.0)

        t0 = perf_counter()
        eval_program(stmts)
        t_ast.append((perf_counter() - t0) * 1000.0)

        t0 = perf_counter()
        run(compiler)
        t_vm.append((perf_counter() - t0) * 1000.0)

    avg_py = sum(t_py) / repeats
    avg_ast = sum(t_ast) / repeats
    avg_vm = sum(t_vm) / repeats
    print(f"\nЗамеры производительности ({iterations} итераций, среднее по {repeats} прогонам):")
    print(f"  CPython напрямую:      {avg_py:8.3f} мс")
    print(f"  Интерпретатор AST:     {avg_ast:8.3f} мс")
    print(f"  Стековая ВМ (байткод): {avg_vm:8.3f} мс (ускорение vs AST: {avg_ast / avg_vm:.2f}x)")


def run_repl() -> None:
    """Интерактивный цикл REPL со статистикой выполненных инструкций."""
    print("\nREPL стековой ВМ (введите 'exit' для выхода):")
    while True:
        try:
            line = input(">>> ").strip()
        except EOFError:
            break
        if not line or line.lower() in ("exit", "quit"):
            break
        try:
            comp = Compiler()
            comp.compile_program(parse(tokenize(line)))
            prof = ProfileStats()
            run(comp, profile=prof)
            print(f"[профиль: выполнено {prof.total_executed} инструкций]")
        except Exception as err:
            print(f"Ошибка: {err}")


def main() -> None:
    """Демонстрирует эталонный листинг, профилирование (вариант 29) и замеры."""
    print("=== 1. Эталонный пример: x = 3; print(x * x + 1) ===")
    comp_ref = Compiler()
    comp_ref.compile_program(parse(tokenize("x = 3; print(x * x + 1)")))
    print(disasm(comp_ref))
    print("Вывод ВМ:")
    run(comp_ref)

    print("\n=== 2. Вариант 29: профилирование и отчёт «горячих» инструкций ===")
    src_loop = "s = 0; i = 1; while i <= 10 { s = s + i; i = i + 1; } print(s);"
    comp_loop = Compiler()
    comp_loop.compile_program(parse(tokenize(src_loop)))
    stats = ProfileStats()
    print("Вывод ВМ:")
    run(comp_loop, profile=stats)
    print("\nАннотированный листинг байткода:")
    print(disasm(comp_loop, profile=stats))
    print("\n" + format_profile_report(comp_loop, stats, top_n=5))

    run_benchmark()


if __name__ == "__main__":
    main()
