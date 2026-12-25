"""lexer_parser.py — лексер, парсер, узлы AST и интерпретатор дерева мини-языка (ЛР № 12)."""

from dataclasses import dataclass


@dataclass
class Number:
    value: int | float


@dataclass
class Variable:
    name: str


@dataclass
class UnaryOp:
    op: str
    operand: object


@dataclass
class BinOp:
    op: str
    left: object
    right: object


@dataclass
class Assign:
    name: str
    expr: object


@dataclass
class Print:
    expr: object


@dataclass
class If:
    condition: object
    then_body: list
    else_body: list


@dataclass
class While:
    condition: object
    body: list


KEYWORDS = {"print", "if", "else", "while"}
DOUBLE_OPS = {"==", "!=", "<=", ">="}
SINGLE_CHARS = set("+-*/=<>(){};,")


@dataclass
class Token:
    kind: str
    value: str


def tokenize(source: str) -> list[Token]:
    """Разбивает исходный код мини-языка на список токенов."""
    tokens: list[Token] = []
    i = 0
    n = len(source)
    while i < n:
        ch = source[i]
        if ch.isspace():
            i += 1
            continue
        if ch == "#":
            while i < n and source[i] != "\n":
                i += 1
            continue
        if source[i : i + 2] in DOUBLE_OPS:
            tokens.append(Token("OP", source[i : i + 2]))
            i += 2
            continue
        if ch in SINGLE_CHARS:
            kind = "SEP" if ch in "(){};," else "OP"
            tokens.append(Token(kind, ch))
            i += 1
            continue
        if ch.isdigit():
            start = i
            while i < n and source[i].isdigit():
                i += 1
            if i + 1 < n and source[i] == "." and source[i + 1].isdigit():
                i += 1
                while i < n and source[i].isdigit():
                    i += 1
                tokens.append(Token("FLOAT", source[start:i]))
            else:
                tokens.append(Token("INT", source[start:i]))
            continue
        if ch.isalpha() or ch == "_":
            start = i
            while i < n and (source[i].isalnum() or source[i] == "_"):
                i += 1
            word = source[start:i]
            tokens.append(Token("KW" if word in KEYWORDS else "ID", word))
            continue
        raise SyntaxError(f"Неизвестный символ: {ch!r}")
    tokens.append(Token("EOF", ""))
    return tokens


class Parser:
    """Парсер рекурсивного спуска мини-языка."""

    def __init__(self, tokens: list[Token]) -> None:
        self.tokens = tokens
        self.pos = 0

    def peek(self, offset: int = 0) -> Token:
        idx = self.pos + offset
        return self.tokens[idx] if idx < len(self.tokens) else self.tokens[-1]

    def advance(self) -> Token:
        tok = self.peek()
        if tok.kind != "EOF":
            self.pos += 1
        return tok

    def match(self, kind: str, value: str | None = None) -> Token | None:
        tok = self.peek()
        if tok.kind == kind and (value is None or tok.value == value):
            self.pos += 1
            return tok
        return None

    def expect(self, kind: str, value: str | None = None) -> Token:
        tok = self.match(kind, value)
        if tok is None:
            want = value if value is not None else kind
            raise SyntaxError(f"Ожидалось {want!r}, получено {self.peek().value!r}")
        return tok

    def parse_program(self) -> list:
        stmts: list = []
        while self.peek().kind != "EOF":
            if self.match("SEP", ";"):
                continue
            stmts.append(self.parse_stmt())
            self.match("SEP", ";")
        return stmts

    def parse_block(self) -> list:
        self.expect("SEP", "{")
        stmts: list = []
        while self.peek().kind != "EOF" and not (
            self.peek().kind == "SEP" and self.peek().value == "}"
        ):
            if self.match("SEP", ";"):
                continue
            stmts.append(self.parse_stmt())
            self.match("SEP", ";")
        self.expect("SEP", "}")
        return stmts

    def parse_stmt(self):
        tok = self.peek()
        if tok.kind == "KW" and tok.value == "print":
            self.advance()
            self.expect("SEP", "(")
            expr = self.parse_expr()
            self.expect("SEP", ")")
            return Print(expr)
        if tok.kind == "KW" and tok.value == "if":
            self.advance()
            cond = self.parse_expr()
            then_body = self.parse_block()
            else_body: list = []
            if self.match("KW", "else"):
                else_body = self.parse_block()
            return If(cond, then_body, else_body)
        if tok.kind == "KW" and tok.value == "while":
            self.advance()
            cond = self.parse_expr()
            body = self.parse_block()
            return While(cond, body)
        if tok.kind == "ID":
            name = self.advance().value
            self.expect("OP", "=")
            return Assign(name, self.parse_expr())
        raise SyntaxError(f"Неожиданный токен в операторе: {tok.value!r}")

    def parse_expr(self):
        return self.parse_cmp()

    def parse_cmp(self):
        node = self.parse_add()
        while self.peek().kind == "OP" and self.peek().value in ("==", "!=", "<", "<=", ">", ">="):
            op = self.advance().value
            node = BinOp(op, node, self.parse_add())
        return node

    def parse_add(self):
        node = self.parse_mul()
        while self.peek().kind == "OP" and self.peek().value in ("+", "-"):
            op = self.advance().value
            node = BinOp(op, node, self.parse_mul())
        return node

    def parse_mul(self):
        node = self.parse_unary()
        while self.peek().kind == "OP" and self.peek().value in ("*", "/"):
            op = self.advance().value
            node = BinOp(op, node, self.parse_unary())
        return node

    def parse_unary(self):
        if self.match("OP", "-"):
            return UnaryOp("-", self.parse_unary())
        return self.parse_primary()

    def parse_primary(self):
        tok = self.peek()
        if tok.kind == "INT":
            self.advance()
            return Number(int(tok.value))
        if tok.kind == "FLOAT":
            self.advance()
            return Number(float(tok.value))
        if tok.kind == "ID":
            self.advance()
            return Variable(tok.value)
        if self.match("SEP", "("):
            node = self.parse_expr()
            self.expect("SEP", ")")
            return node
        raise SyntaxError(f"Неожиданный токен в выражении: {tok.value!r}")


def parse(tokens: list[Token]) -> list:
    """Разбирает список токенов в AST."""
    return Parser(tokens).parse_program()


def eval_expr(node, env: dict):
    """Вычисляет выражение рекурсивным обходом AST."""
    if isinstance(node, Number):
        return node.value
    if isinstance(node, Variable):
        if node.name not in env:
            raise NameError(f"Необъявленная переменная: {node.name}")
        return env[node.name]
    if isinstance(node, UnaryOp):
        if node.op == "-":
            return -eval_expr(node.operand, env)
        raise TypeError(f"Неизвестный унарный оператор: {node.op}")
    if isinstance(node, BinOp):
        left = eval_expr(node.left, env)
        right = eval_expr(node.right, env)
        if node.op == "+":
            return left + right
        if node.op == "-":
            return left - right
        if node.op == "*":
            return left * right
        if node.op == "/":
            if right == 0:
                raise ZeroDivisionError("деление на ноль")
            return left / right
        if node.op == "==":
            return int(left == right)
        if node.op == "!=":
            return int(left != right)
        if node.op == "<":
            return int(left < right)
        if node.op == "<=":
            return int(left <= right)
        if node.op == ">":
            return int(left > right)
        if node.op == ">=":
            return int(left >= right)
    raise TypeError(f"Неизвестный узел выражения: {node!r}")


def eval_program(stmts: list, output: list | None = None) -> dict:
    """Интерпретирует AST-программу рекурсивным обходом дерева."""
    env: dict = {}

    def exec_block(block: list) -> None:
        for stmt in block:
            if isinstance(stmt, Assign):
                env[stmt.name] = eval_expr(stmt.expr, env)
            elif isinstance(stmt, Print):
                val = eval_expr(stmt.expr, env)
                if output is not None:
                    output.append(val)
                else:
                    print(val)
            elif isinstance(stmt, If):
                if eval_expr(stmt.condition, env):
                    exec_block(stmt.then_body)
                else:
                    exec_block(stmt.else_body)
            elif isinstance(stmt, While):
                while eval_expr(stmt.condition, env):
                    exec_block(stmt.body)
            else:
                raise TypeError(f"Неизвестный оператор: {stmt!r}")

    exec_block(stmts)
    return env
