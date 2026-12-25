"""tests.py — модульные и интеграционные тесты компилятора, ВМ и профилировщика (ЛР № 12)."""

import random
import unittest

from compiler import Compiler
from disasm import disasm, format_profile_report
from lexer_parser import eval_program, parse, tokenize
from vm import ProfileStats, VMRuntimeError, run


def execute_vm(source: str, profile: ProfileStats | None = None) -> list:
    """Компилирует и исполняет программу на стековой ВМ."""
    out: list = []
    comp = Compiler()
    comp.compile_program(parse(tokenize(source)))
    run(comp, output=out, profile=profile)
    return out


class TestCompilerVMAndProfiler(unittest.TestCase):
    """Тесты компилятора, ВМ, инварианта стека и варианта 29 (профилирование)."""

    def test_reference_listing(self) -> None:
        comp = Compiler()
        comp.compile_program(parse(tokenize("x = 3; print(x * x + 1)")))
        expected = [
            ("LOAD_CONST", 0),
            ("STORE_VAR", 0),
            ("LOAD_VAR", 0),
            ("LOAD_VAR", 0),
            ("MUL", None),
            ("LOAD_CONST", 1),
            ("ADD", None),
            ("PRINT", None),
            ("HALT", None),
        ]
        self.assertEqual([(ins.op, ins.arg) for ins in comp.code], expected)
        self.assertIn("LOAD_CONST", disasm(comp))
        prof = ProfileStats()
        out: list = []
        run(comp, output=out, profile=prof)
        self.assertEqual(out, [10])
        self.assertEqual(prof.total_executed, 9)

    def test_sub_div_operand_order_and_uminus(self) -> None:
        self.assertEqual(
            execute_vm("print(15 - 4); print(24 / 6); print(-9 + 4);"),
            [11, 4.0, -5],
        )

    def test_if_else_and_nested_while_patches(self) -> None:
        src = (
            "s = 0; i = 1; "
            "while i <= 3 { "
            "  j = 1; "
            "  while j <= 2 { "
            "    if i == j { s = s + 10; } else { s = s + 1; } "
            "    j = j + 1; "
            "  } "
            "  i = i + 1; "
            "} "
            "print(s);"
        )
        self.assertEqual(execute_vm(src), [24])

    def test_runtime_errors(self) -> None:
        with self.assertRaises(VMRuntimeError):
            execute_vm("x = 5 / 0;")
        with self.assertRaises(VMRuntimeError):
            execute_vm("print(missing_var);")

    def test_stack_invariant_on_halt(self) -> None:
        comp = Compiler()
        comp.emit("LOAD_CONST", comp.const_index(7))
        comp.emit("HALT")
        with self.assertRaises(RuntimeError):
            run(comp)

    def test_variant_29_profiler_counts_and_hotspots(self) -> None:
        src = "s = 0; i = 1; while i <= 10 { s = s + i; i = i + 1; } print(s);"
        comp = Compiler()
        comp.compile_program(parse(tokenize(src)))
        prof = ProfileStats()
        out: list = []
        run(comp, output=out, profile=prof)

        self.assertEqual(out, [55])
        # Согласованность счётчиков: сумма по опкодам == сумма по IP == total_executed
        self.assertEqual(prof.total_executed, sum(prof.op_counts.values()))
        self.assertEqual(prof.total_executed, sum(prof.ip_counts.values()))
        # Цикл 10 итераций -> LOOP выполняется ровно 10 раз, условие LE — 11 раз
        self.assertEqual(prof.op_counts["LOOP"], 10)
        self.assertEqual(prof.op_counts["LE"], 11)
        self.assertEqual(prof.op_counts["HALT"], 1)

        hot_ops = prof.hot_opcodes(top_n=3)
        self.assertEqual(hot_ops[0][0], "LOAD_VAR")
        self.assertGreaterEqual(hot_ops[0][1], hot_ops[1][1])
        report = format_profile_report(comp, prof, top_n=5)
        self.assertIn("Всего выполнено инструкций ВМ", report)
        self.assertIn("LOAD_VAR", report)

    def test_50_random_programs_ast_vs_vm_equivalence(self) -> None:
        rng = random.Random(292026)
        for _ in range(50):
            a = rng.randint(1, 20)
            b = rng.randint(1, 10)
            c = rng.randint(1, 15)
            limit = rng.randint(2, 6)
            src = (
                f"a = {a}; b = {b}; c = {c}; acc = 0; i = 0; "
                f"while i < {limit} {{ "
                f"  if a - b < c {{ acc = acc + (a * 2 - b); }} "
                f"  else {{ acc = acc + (a - b) / 2; }} "
                f"  i = i + 1; "
                f"}} "
                f"print(acc);"
            )
            stmts = parse(tokenize(src))
            ast_out: list = []
            eval_program(stmts, output=ast_out)

            vm_out: list = []
            comp = Compiler()
            comp.compile_program(stmts)
            run(comp, output=vm_out)
            self.assertEqual(vm_out, ast_out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
