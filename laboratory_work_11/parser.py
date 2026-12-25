"""parser.py — синтаксический анализатор методом рекурсивного спуска (ЛР № 11)."""

from ast_nodes import (
    БинОп,
    Блок,
    Возврат,
    Если,
    Имя,
    Объявл,
    Печать,
    Пока,
    Присв,
    Программа,
    Строка,
    УнОп,
    Число,
)
from lexer import Token
from tokens import EOF, FLOAT, ID, INT, KW, OP, SEP, STR

TYPES = {"целое", "цел", "вещ", "вещественное", "строка"}


class ParseError(Exception):
    """Ошибка синтаксического анализа с координатами токена сбоя."""

    def __init__(self, msg: str, tok: Token) -> None:
        super().__init__(msg)
        self.msg = msg
        self.tok = tok

    def where(self) -> str:
        return f"[{self.tok.line}:{self.tok.col}]"

    def __str__(self) -> str:
        return f"ParseError {self.where()}: {self.msg}"


class Parser:
    """Парсер языка «Бауманец» на основе LL(1)-грамматики и рекурсивного спуска."""

    def __init__(self, toks: list[Token]) -> None:
        self.toks = toks
        self.pos = 0

    def peek(self, k: int = 0) -> Token:
        j = self.pos + k
        return self.toks[j] if j < len(self.toks) else self.toks[-1]

    def next(self) -> Token:
        tok = self.peek()
        if tok.kind != EOF:
            self.pos += 1
        return tok

    def match(self, kind: str, val: str | None = None) -> Token | None:
        tok = self.peek()
        if tok.kind == kind and (val is None or tok.value == val):
            self.pos += 1
            return tok
        return None

    def expect(self, kind: str, val: str | None = None) -> Token:
        tok = self.match(kind, val)
        if tok is None:
            want = val if val is not None else kind
            raise ParseError(
                f"ожидалось {want}, получено {self.peek().value!r}",
                self.peek(),
            )
        return tok

    def parse_program(self) -> Программа:
        """программа -> 'программа' ИДЕНТ '{' СписокОператоров '}' 'конец'."""
        self.expect(KW, "программа")
        name = self.expect(ID)
        self.expect(SEP, "{")
        body = self.parse_statements()
        self.expect(SEP, "}")
        tok = self.peek()
        if not ((tok.kind in (KW, ID)) and tok.value == "конец"):
            raise ParseError("ожидалось 'конец'", tok)
        self.pos += 1
        return Программа(name=name.value, body=body)

    def parse_statements(self) -> list:
        out = []
        while True:
            tok = self.peek()
            if tok.kind == EOF or (tok.kind == SEP and tok.value == "}"):
                break
            out.append(self.parse_statement())
        return out

    def parse_statement(self):
        tok = self.peek()
        if tok.kind == KW and tok.value == "если":
            return self.parse_if()
        if tok.kind == KW and tok.value == "пока":
            return self.parse_while()
        if tok.kind == KW and tok.value == "печать":
            return self.parse_print()
        if tok.kind == KW and tok.value == "возврат":
            return self.parse_return()
        if tok.kind == SEP and tok.value == "{":
            return self.parse_block()
        if tok.kind == ID:
            nxt = self.peek(1)
            if nxt.kind == SEP and nxt.value == ":":
                return self.parse_decl()
            return self.parse_assign()
        raise ParseError(f"неожиданный токен {tok.value!r}", tok)

    def parse_block(self) -> Блок:
        self.expect(SEP, "{")
        body = self.parse_statements()
        self.expect(SEP, "}")
        return Блок(body=body)

    def parse_decl(self) -> Объявл:
        name = self.expect(ID)
        self.expect(SEP, ":")
        tok = self.peek()
        if tok.kind == KW and tok.value in TYPES:
            self.pos += 1
            typ = tok.value
        else:
            raise ParseError("ожидался тип", tok)
        init = None
        if self.match(OP, "="):
            init = self.parse_expression()
        self.expect(SEP, ";")
        return Объявл(name=name.value, typ=typ, init=init)

    def parse_assign(self) -> Присв:
        name = self.expect(ID)
        tok = self.peek()
        if tok.kind == OP and tok.value in ("=", "+=", "-="):
            self.pos += 1
            expr = self.parse_expression()
            self.expect(SEP, ";")
            return Присв(name=name.value, op=tok.value, expr=expr)
        raise ParseError(
            f"ожидался оператор присваивания, получено {tok.value!r}",
            tok,
        )

    def parse_if(self) -> Если:
        self.next()
        cond = self.parse_expression()
        self.expect(SEP, "{")
        then_body = self.parse_statements()
        self.expect(SEP, "}")
        else_body = None
        if self.match(KW, "иначе"):
            self.expect(SEP, "{")
            else_body = self.parse_statements()
            self.expect(SEP, "}")
        return Если(cond=cond, then=then_body, els=else_body)

    def parse_while(self) -> Пока:
        self.next()
        cond = self.parse_expression()
        self.expect(SEP, "{")
        body = self.parse_statements()
        self.expect(SEP, "}")
        return Пока(cond=cond, body=body)

    def parse_print(self) -> Печать:
        self.match(KW, "печать")
        args = []
        if self.peek().kind == OP and self.peek().value == "(":
            self.pos += 1
            args.append(self.parse_expression())
            while self.match(SEP, ","):
                args.append(self.parse_expression())
            self.expect(OP, ")")
        self.expect(SEP, ";")
        return Печать(args=args)

    def parse_return(self) -> Возврат:
        self.match(KW, "возврат")
        expr = None
        if not (self.peek().kind == SEP and self.peek().value == ";"):
            expr = self.parse_expression()
        self.expect(SEP, ";")
        return Возврат(expr=expr)

    def parse_expression(self):
        return self.parse_or()

    def parse_or(self):
        node = self.parse_and()
        while self.peek().kind == OP and self.peek().value == "||":
            op = self.next().value
            node = БинОп(op=op, l=node, r=self.parse_and())
        return node

    def parse_and(self):
        node = self.parse_cmp()
        while self.peek().kind == OP and self.peek().value == "&&":
            op = self.next().value
            node = БинОп(op=op, l=node, r=self.parse_cmp())
        return node

    def parse_cmp(self):
        node = self.parse_sum()
        while self.peek().kind == OP and self.peek().value in (
            "==",
            "!=",
            "<",
            ">",
            "<=",
            ">=",
        ):
            op = self.next().value
            node = БинОп(op=op, l=node, r=self.parse_sum())
        return node

    def parse_sum(self):
        node = self.parse_term()
        while self.peek().kind == OP and self.peek().value in ("+", "-"):
            op = self.next().value
            node = БинОп(op=op, l=node, r=self.parse_term())
        return node

    def parse_term(self):
        node = self.parse_unary()
        while self.peek().kind == OP and self.peek().value in ("*", "/", "%"):
            op = self.next().value
            node = БинОп(op=op, l=node, r=self.parse_unary())
        return node

    def parse_unary(self):
        tok = self.peek()
        if tok.kind == OP and tok.value in ("!", "-", "+"):
            self.pos += 1
            return УнОп(op=tok.value, operand=self.parse_unary())
        return self.parse_primary()

    def parse_primary(self):
        tok = self.peek()
        if tok.kind == INT:
            self.pos += 1
            return Число(value=int(tok.value))
        if tok.kind == FLOAT:
            self.pos += 1
            return Число(value=float(tok.value))
        if tok.kind == STR:
            self.pos += 1
            return Строка(value=tok.value)
        if tok.kind == ID:
            self.pos += 1
            return Имя(name=tok.value)
        if tok.kind == OP and tok.value == "(":
            self.pos += 1
            node = self.parse_expression()
            self.expect(OP, ")")
            return node
        raise ParseError(f"неожиданный токен {tok.value!r}", tok)
