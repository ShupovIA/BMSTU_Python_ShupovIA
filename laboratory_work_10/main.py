"""main.py — точка входа лексического анализатора языка «Бауманец» (ЛР № 10, вариант 14)."""

import sys
from pathlib import Path

from lexer import Lexer
from tokens import Token


def print_token_table(tokens: list[Token]) -> None:
    """Выводит таблицу токенов в выровненном табличном виде."""
    header = f"{'№':>4}  {'Тип':<8}  {'Значение':<32}  {'Строка':>6}  {'Столбец':>7}"
    print(header)
    print("-" * len(header))
    for num, tok in enumerate(tokens, start=1):
        val_repr = repr(tok.value)
        print(f"{num:>4}  {tok.type:<8}  {val_repr:<32}  {tok.line:>6}  {tok.col:>7}")


def main() -> int:
    if len(sys.argv) >= 2:
        src_path = Path(sys.argv[1])
    else:
        src_path = Path(__file__).resolve().parent / "tests" / "positive_01.src"

    try:
        source = src_path.read_text(encoding="utf-8")
    except OSError as err:
        print(f"Ошибка чтения файла {src_path}: {err}", file=sys.stderr)
        return 2

    tokens, errors = Lexer(source).tokenize()
    print_token_table(tokens)

    if errors:
        print("\nОбнаружены лексические ошибки:", file=sys.stderr)
        for err in errors:
            print(f"  LexError: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
