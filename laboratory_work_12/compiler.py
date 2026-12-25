"""compiler.py — компилятор AST в стековый байткод (ЛР № 12, вариант 29).

Поддерживает пул констант, таблицу имён переменных, однопроходную патчевую
схему переходов и сохранение аннотаций инструкций для профилирования (вариант 29).
"""

from dataclasses import dataclass

from lexer_parser import Assign, BinOp, If, Number, Print, UnaryOp, Variable, While

BIN_OP_CODES: dict[str, str] = {
    "+": "ADD",
    "-": "SUB",
    "*": "MUL",
    "/": "DIV",
    "==": "EQ",
    "!=": "NE",
    "<": "LT",
    "<=": "LE",
    ">": "GT",
    ">=": "GE",
}


@dataclass
class Instruction:
    """Инструкция стекового байткода: код операции, аргумент и метка-аннотация."""

    op: str
    arg: int | None = None
    note: str = ""


class Compiler:
    """Компилирует AST в байткод стековой виртуальной машины.

    Контракт: каждое выражение оставляет на стеке ровно 1 значение,
    каждый оператор сохраняет глубину стека неизменной.
    """

    def __init__(self) -> None:
        self.code: list[Instruction] = []
        self.consts: list = []
        self.names: dict[str, int] = {}

    def emit(self, op: str, arg: int | None = None, note: str = "") -> int:
        """Добавляет инструкцию в байткод и возвращает её индекс (для патчей)."""
        self.code.append(Instruction(op, arg, note))
        return len(self.code) - 1

    def const_index(self, value) -> int:
        """Возвращает индекс константы в пуле consts."""
        for idx, existing in enumerate(self.consts):
            if type(existing) is type(value) and existing == value:
                return idx
        self.consts.append(value)
        return len(self.consts) - 1

    def var_index(self, name: str) -> int:
        """Разрешает имя переменной в индекс таблицы names."""
        if name not in self.names:
            self.names[name] = len(self.names)
        return self.names[name]

    def compile_expr(self, node) -> None:
        """Компилирует узел выражения."""
        if isinstance(node, Number):
            idx = self.const_index(node.value)
            self.emit("LOAD_CONST", idx, f"const {node.value}")
        elif isinstance(node, Variable):
            idx = self.var_index(node.name)
            self.emit("LOAD_VAR", idx, f"var {node.name}")
        elif isinstance(node, UnaryOp):
            self.compile_expr(node.operand)
            if node.op == "-":
                self.emit("UMINUS")
            else:
                raise TypeError(f"Неизвестный унарный оператор: {node.op}")
        elif isinstance(node, BinOp):
            self.compile_expr(node.left)
            self.compile_expr(node.right)
            if node.op not in BIN_OP_CODES:
                raise TypeError(f"Неизвестный бинарный оператор: {node.op}")
            self.emit(BIN_OP_CODES[node.op])
        else:
            raise TypeError(f"Неизвестный узел выражения: {node!r}")

    def compile_stmt(self, node) -> None:
        """Компилирует оператор AST с однопроходными патчами переходов."""
        if isinstance(node, Assign):
            self.compile_expr(node.expr)
            idx = self.var_index(node.name)
            self.emit("STORE_VAR", idx, f"var {node.name}")
        elif isinstance(node, Print):
            self.compile_expr(node.expr)
            self.emit("PRINT")
        elif isinstance(node, If):
            self.compile_expr(node.condition)
            patch_false = self.emit("JUMP_IF_FALSE", note="if-false")
            for stmt in node.then_body:
                self.compile_stmt(stmt)
            if node.else_body:
                patch_end = self.emit("JUMP_FWD", note="if-end")
                self.code[patch_false].arg = len(self.code)
                for stmt in node.else_body:
                    self.compile_stmt(stmt)
                self.code[patch_end].arg = len(self.code)
            else:
                self.code[patch_false].arg = len(self.code)
        elif isinstance(node, While):
            loop_start = len(self.code)
            self.compile_expr(node.condition)
            patch_exit = self.emit("JUMP_IF_FALSE", note="while-exit")
            for stmt in node.body:
                self.compile_stmt(stmt)
            self.emit("LOOP", loop_start, "while-back")
            self.code[patch_exit].arg = len(self.code)
        else:
            raise TypeError(f"Неизвестный оператор AST: {node!r}")

    def compile_program(self, stmts: list) -> None:
        """Компилирует программу и завершает её инструкцией HALT."""
        for stmt in stmts:
            self.compile_stmt(stmt)
        self.emit("HALT")
