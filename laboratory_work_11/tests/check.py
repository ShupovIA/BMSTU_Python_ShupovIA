"""tests/check.py — самопроверка парсера (18 проверок без сторонних библиотек)."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from lexer import LexError, tokenize
from parser import ParseError, Parser

OK, FAIL = 0, 0


def line_col(src: str, idx: int) -> tuple[int, int]:
    line = src.count("\n", 0, idx) + 1
    col = idx - (src.rfind("\n", 0, idx) + 1) + 1
    return line, col


def run(src: str):
    try:
        toks = tokenize(src)
    except LexError as err:
        return None, f"LexError {err.where()}: {err.msg}"
    try:
        tree = Parser(toks).parse_program()
    except ParseError as err:
        return None, f"ParseError {err.where()}: {err.msg}"
    return tree, None


def walk(node):
    yield node
    for key in ("l", "r", "operand", "cond", "init", "expr"):
        val = getattr(node, key, None)
        if val is not None:
            yield from walk(val)
    for attr in ("body", "then", "els", "args"):
        val = getattr(node, attr, None)
        if isinstance(val, list):
            for stmt in val:
                yield from walk(stmt)


def decls(tree) -> dict:
    return {n.name: n for n in walk(tree) if n.kind == "Объявл"}


def check(num: int, cond: bool, actual: str = "") -> None:
    global OK, FAIL
    if cond:
        OK += 1
        print(f"[{num:02d}] PASS  {actual}")
    else:
        FAIL += 1
        print(f"[{num:02d}] FAIL  {actual}")


src = "программа Т { x : целое = 2 + 3; } конец"
t, err = run(src)
check(1, t is not None and t.kind == "Программа", "Программа")

src = 'программа Т { x : целое; y : строка = "текст"; } конец'
t, err = run(src)
d = decls(t) if t else {}
check(2, bool(t) and d["x"].init is None and d["y"].init.kind == "Строка", "Объявл")

src = "программа Т { a : вещ = 3.14; b : целое = 0x1F; c : целое = 0b1010; d : вещ = 1e-5; } конец"
t, err = run(src)
d = decls(t) if t else {}
check(
    3,
    bool(t)
    and d["a"].init.value == 3.14
    and d["b"].init.value == 31
    and d["c"].init.value == 10
    and d["d"].init.value == 1e-5,
    "литералы",
)

src = "программа Т { s = 2 + x * 3; } конец"
t, err = run(src)
st = t.body[0] if t else None
ok = (
    st is not None
    and st.kind == "Присв"
    and st.expr.kind == "БинОп"
    and st.expr.op == "+"
    and st.expr.l.kind == "Число"
    and st.expr.l.value == 2
    and st.expr.r.kind == "БинОп"
    and st.expr.r.op == "*"
)
check(4, ok, "2 + x * 3")

src = "программа Т { s = 1 - 2 - 3; } конец"
t, err = run(src)
st = t.body[0] if t else None
check(5, st is not None and st.expr.op == "-" and st.expr.l.kind == "БинОп" and st.expr.l.op == "-", "1-2-3")

src = "программа Т { s = (2 + 3) * 4; } конец"
t, err = run(src)
st = t.body[0] if t else None
check(6, st is not None and st.expr.op == "*" and st.expr.l.kind == "БинОп" and st.expr.l.op == "+", "(2+3)*4")

src = "программа Т { s = -x + !y; } конец"
t, err = run(src)
st = t.body[0] if t else None
check(
    7,
    st is not None
    and st.expr.op == "+"
    and st.expr.l.kind == "УнОп"
    and st.expr.l.op == "-"
    and st.expr.r.kind == "УнОп"
    and st.expr.r.op == "!",
    "унарные",
)

src = "программа Т { если x != 3 && y > 0 || 1 == 2 { печать; } } конец"
t, err = run(src)
e = t.body[0] if t else None
check(8, e is not None and e.kind == "Если" and e.cond.op == "||", "|| выше &&")

src = 'программа Т { если x < 10 { печать(x); } иначе { печать("много"); } } конец'
t, err = run(src)
e = t.body[0] if t else None
check(
    9,
    e is not None and e.kind == "Если" and len(e.then) == 1 and e.els is not None and len(e.els) == 1,
    "если/иначе",
)

src = "программа Т { пока i < 5 { i += 1; } } конец"
t, err = run(src)
e = t.body[0] if t else None
check(10, e is not None and e.kind == "Пока" and len(e.body) == 1, "пока")

src = "программа Т { печать; печать(x); } конец"
t, err = run(src)
ok = (
    t is not None
    and t.body[0].kind == "Печать"
    and t.body[0].args == []
    and t.body[1].kind == "Печать"
    and t.body[1].args[0].kind == "Имя"
)
check(11, ok, "печать; / печать(x);")

src = "программа Т { возврат x * 2; } конец"
t, err = run(src)
check(12, t is not None and t.body[0].kind == "Возврат" and t.body[0].expr.op == "*", "возврат")

src = "программа Т { s += 1; s -= 2; } конец"
t, err = run(src)
check(13, t is not None and t.body[0].op == "+=" and t.body[1].op == "-=", "+= и -=")

src = 'программа Т { печать("привет\\n"); } конец'
t, err = run(src)
check(14, t is not None and t.body[0].args[0].value == "привет\n", "escape \\n")

src = "программа Т {\n  $\n} конец"
ln, cl = line_col(src, src.index("$"))
t, err = run(src)
check(15, err is not None and err.startswith("LexError") and f"[{ln}:{cl}]" in err, f"$ -> [{ln}:{cl}]")

src = 'программа Т { s : строка = "абв; } конец'
t, err = run(src)
check(16, err is not None and "незакрытый" in err, "незакрытая строка")

src = 'программа Т { s : строка = "а\\qб"; } конец'
ln, cl = line_col(src, src.index("\\"))
t, err = run(src)
check(17, err is not None and "escape" in err and f"[{ln}:{cl}]" in err, f"escape -> [{ln}:{cl}]")

src = "программа Т {\n  x : целое = 2\n} конец"
ln, cl = line_col(src, src.rindex("}"))
t, err = run(src)
check(
    18,
    err is not None and err.startswith("ParseError") and "ожидалось ;" in err and f"[{ln}:{cl}]" in err,
    f"нет ; -> [{ln}:{cl}]",
)

print(f"итог: {OK}/{OK + FAIL}, код возврата {1 if FAIL else 0}")
sys.exit(1 if FAIL else 0)
