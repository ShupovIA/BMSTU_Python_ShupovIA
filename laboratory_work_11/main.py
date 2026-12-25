"""main.py — запуск парсера языка «Бауманец» и печать АСТ (ЛР № 11)."""

import sys

from lexer import LexError, tokenize
from parser import ParseError, Parser


def dump(node, indent: int = 0) -> None:
    """Печатает абстрактное синтаксическое дерево с отступами по 2 пробела."""
    pad = "  " * indent
    k = node.kind
    if k == "Число":
        print(f"{pad}Число[{node.value}]")
    elif k == "Строка":
        print(f"{pad}Строка[{node.value}]")
    elif k == "Имя":
        print(f"{pad}Имя[{node.name}]")
    elif k == "БинОп":
        print(f"{pad}БинОп[{node.op}]")
        dump(node.l, indent + 1)
        dump(node.r, indent + 1)
    elif k == "УнОп":
        print(f"{pad}УнОп[{node.op}]")
        dump(node.operand, indent + 1)
    elif k == "Программа":
        print(f"{pad}Программа[{node.name}]")
        for stmt in node.body:
            dump(stmt, indent + 1)
    elif k == "Объявл":
        print(f"{pad}Объявл[{node.name} : {node.typ}]")
        if node.init is not None:
            dump(node.init, indent + 1)
    elif k == "Присв":
        print(f"{pad}Присв[{node.name} {node.op}]")
        dump(node.expr, indent + 1)
    elif k == "Если":
        print(f"{pad}Если")
        dump(node.cond, indent + 1)
        for stmt in node.then:
            dump(stmt, indent + 1)
        if node.els:
            print(f"{pad}иначе")
            for stmt in node.els:
                dump(stmt, indent + 1)
    elif k == "Пока":
        print(f"{pad}Пока")
        dump(node.cond, indent + 1)
        for stmt in node.body:
            dump(stmt, indent + 1)
    elif k == "Печать":
        print(f"{pad}Печать")
        for arg in node.args:
            dump(arg, indent + 1)
    elif k == "Возврат":
        print(f"{pad}Возврат")
        if node.expr is not None:
            dump(node.expr, indent + 1)
    elif k == "Блок":
        print(f"{pad}Блок")
        for stmt in node.body:
            dump(stmt, indent + 1)
    else:
        print(f"{pad}{k}")


def main() -> int:
    """Точка входа CLI-приложения."""
    if len(sys.argv) < 2:
        print("использование: python3 main.py <файл.src>")
        return 2
    try:
        with open(sys.argv[1], encoding="utf-8") as fin:
            src = fin.read()
    except OSError as err:
        print(f"не удалось открыть файл: {err}")
        return 2
    try:
        toks = tokenize(src)
    except LexError as err:
        print(err)
        return 1
    try:
        tree = Parser(toks).parse_program()
    except ParseError as err:
        print(err)
        return 1
    print("разбор завершён без ошибок")
    dump(tree)
    return 0


if __name__ == "__main__":
    sys.exit(main())
