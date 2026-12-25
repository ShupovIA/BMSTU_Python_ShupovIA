"""lexer.py — лексический анализатор языка «Бауманец» (согласован с ЛР № 11)."""

from tokens import EOF, FLOAT, ID, INT, KEYWORDS, KW, OP, SEP, STR


class Token:
    """Токен входного потока с типом, значением и координатами."""

    __slots__ = ("kind", "value", "line", "col")

    def __init__(self, kind: str, value: str, line: int, col: int) -> None:
        self.kind = kind
        self.value = value
        self.line = line
        self.col = col

    def __repr__(self) -> str:
        return f"{self.kind}:{self.value!r}@{self.line}:{self.col}"


class LexError(Exception):
    """Ошибка лексического анализа с координатами [строка:столбец]."""

    def __init__(self, msg: str, line: int, col: int) -> None:
        super().__init__(msg)
        self.msg = msg
        self.line = line
        self.col = col

    def where(self) -> str:
        return f"[{self.line}:{self.col}]"

    def __str__(self) -> str:
        return f"LexError {self.where()}: {self.msg}"


TWO_OPS = {"==", "!=", "<=", ">=", "&&", "||", "+=", "-="}
SINGLES = set("+-*/%=<>!(){};:,")
PUNCT = set(";:,{}")


def tokenize(src: str) -> list[Token]:
    """Преобразует исходный текст на языке «Бауманец» в список токенов."""
    toks: list[Token] = []
    i = 0
    n = len(src)
    line = 1
    col = 1

    def adv(k: int = 1) -> None:
        nonlocal i, line, col
        for _ in range(k):
            if i < n and src[i] == "\n":
                line += 1
                col = 1
            else:
                col += 1
            i += 1

    while i < n:
        c = src[i]
        if c in " \t\r\n":
            adv()
            continue
        if c == "#":
            while i < n and src[i] != "\n":
                adv()
            continue
        if src[i : i + 2] in TWO_OPS:
            toks.append(Token(OP, src[i : i + 2], line, col))
            adv(2)
            continue
        if c in SINGLES:
            toks.append(Token(SEP if c in PUNCT else OP, c, line, col))
            adv()
            continue
        if c == '"':
            sl, sc = line, col
            adv()
            buf: list[str] = []
            while i < n and src[i] != '"':
                if src[i] == "\\":
                    if i + 1 >= n:
                        raise LexError("незакрытый строковый литерал", line, col)
                    esc = src[i + 1]
                    if esc not in 'nt\\"':
                        raise LexError(
                            f"недопустимая escape-последовательность '\\{esc}'",
                            line,
                            col,
                        )
                    buf.append({"n": "\n", "t": "\t", "\\": "\\", '"': '"'}[esc])
                    adv(2)
                    continue
                buf.append(src[i])
                adv()
            if i >= n:
                raise LexError("незакрытый строковый литерал", sl, sc)
            adv()
            toks.append(Token(STR, "".join(buf), sl, sc))
            continue
        if c.isdigit():
            sl, sc = line, col
            if c == "0" and i + 1 < n and src[i + 1] in "xX":
                adv(2)
                d0 = i
                while i < n and src[i] in "0123456789abcdefABCDEF":
                    adv()
                if i == d0:
                    raise LexError("ожидалась шестнадцатеричная цифра", line, col)
                if i < n and (src[i].isalnum() or src[i] == "_"):
                    raise LexError("недопустимый литерал", line, col)
                toks.append(Token(INT, str(int(src[d0:i], 16)), sl, sc))
                continue
            if c == "0" and i + 1 < n and src[i + 1] in "bB":
                adv(2)
                d0 = i
                while i < n and src[i] in "01":
                    adv()
                if i == d0:
                    raise LexError("ожидалась двоичная цифра", line, col)
                if i < n and (src[i].isalnum() or src[i] == "_"):
                    raise LexError("недопустимый литерал", line, col)
                toks.append(Token(INT, str(int(src[d0:i], 2)), sl, sc))
                continue
            d0 = i
            while i < n and src[i].isdigit():
                adv()
            is_float = False
            if i + 1 < n and src[i] == "." and src[i + 1].isdigit():
                is_float = True
                adv()
                while i < n and src[i].isdigit():
                    adv()
            if i < n and src[i] in "eE":
                j = i + 1
                if j < n and (
                    src[j].isdigit()
                    or (src[j] in "+-" and j + 1 < n and src[j + 1].isdigit())
                ):
                    is_float = True
                    adv()
                    if src[i] in "+-":
                        adv()
                    while i < n and src[i].isdigit():
                        adv()
            toks.append(Token(FLOAT if is_float else INT, src[d0:i], sl, sc))
            continue
        if c.isalpha() or c == "_":
            s0 = i
            sl, sc = line, col
            while i < n and (src[i].isalnum() or src[i] == "_"):
                adv()
            text = src[s0:i]
            toks.append(Token(KW if text in KEYWORDS else ID, text, sl, sc))
            continue
        raise LexError(f"неизвестный символ '{c}'", line, col)

    toks.append(Token(EOF, "", line, col))
    return toks
