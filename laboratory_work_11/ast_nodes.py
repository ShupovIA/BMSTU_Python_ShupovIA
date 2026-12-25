"""ast_nodes.py — 13 узлов абстрактного синтаксического дерева языка «Бауманец»."""


class Node:
    """Базовый узел АСТ."""

    def __init__(self, kind: str | None = None, **attrs) -> None:
        self.kind = kind if kind is not None else self.__class__.__name__
        for key, val in attrs.items():
            setattr(self, key, val)


class Программа(Node):
    pass


class Объявл(Node):
    pass


class Присв(Node):
    pass


class Если(Node):
    pass


class Пока(Node):
    pass


class Печать(Node):
    pass


class Возврат(Node):
    pass


class Блок(Node):
    pass


class БинОп(Node):
    pass


class УнОп(Node):
    pass


class Число(Node):
    pass


class Строка(Node):
    pass


class Имя(Node):
    pass
