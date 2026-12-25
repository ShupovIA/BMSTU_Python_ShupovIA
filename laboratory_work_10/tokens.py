"""tokens.py — типы токенов и словарь языка «Бауманец» (ЛР № 10, вариант 14)."""

from dataclasses import dataclass

# 10 типов токенов: KW, BOOL, ID, SPEC_ID, INT, FLOAT, STR, OP, SEP, EOF
KEYWORDS: set[str] = {
    "если",
    "иначе",
    "пока",
    "возврат",
    "функция",
    "программа",
    "конец",
}

BOOL_LITERALS: set[str] = {"истина", "ложь"}
ID_PREFIXES: set[str] = {"$", "@"}

DOUBLE_OPS: set[str] = {"==", "!=", "<=", ">=", "+=", "-=", "&&", "||", "++"}
SINGLE_OPS: set[str] = set("+-*/%=<>!")
SEPARATORS: set[str] = set("(){}[],;.:")

TAB_WIDTH: int = 4


@dataclass
class Token:
    """Токен с типом, значением и координатами [строка:столбец]."""

    type: str
    value: str
    line: int
    col: int

    def __repr__(self) -> str:
        return f"{self.type}({self.value!r}) [{self.line}:{self.col}]"
