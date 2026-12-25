"""disasm.py — дизассемблер и генератор отчёта профилирования (ЛР № 12, вариант 29)."""

from compiler import Compiler
from vm import ProfileStats


def disasm(compiler: Compiler, profile: ProfileStats | None = None) -> str:
    """Возвращает читаемый листинг байткода (при наличии profile — с числом выполнений)."""
    lines: list[str] = []
    for index, instr in enumerate(compiler.code):
        arg_str = "" if instr.arg is None else f"  {instr.arg}"
        base = f"{index:2d}  {instr.op:<14}{arg_str}"
        if profile is not None:
            hits = profile.ip_counts.get(index, 0)
            pct = (hits / profile.total_executed * 100.0) if profile.total_executed else 0.0
            lines.append(f"{base:<26} ; exec={hits:<6d} ({pct:5.1f}%)")
        else:
            lines.append(base)
    return "\n".join(lines)


def format_profile_report(
    compiler: Compiler, profile: ProfileStats, top_n: int = 5
) -> str:
    """Формирует сводный отчёт профилирования и список «горячих» инструкций."""
    lines = [
        f"Всего выполнено инструкций ВМ: {profile.total_executed}",
        "",
        f"Топ-{top_n} «горячих» кодов операций:",
        "  Операция         Выполнений    Доля",
        "  ------------------------------------",
    ]
    for op, cnt, pct in profile.hot_opcodes(top_n):
        lines.append(f"  {op:<14}  {cnt:>10d}  {pct:6.2f}%")

    lines.extend([
        "",
        f"Топ-{top_n} «горячих» адресов инструкций (IP):",
        "  IP  Инструкция       Арг   Выполнений    Доля",
        "  ----------------------------------------------",
    ])
    for idx, op, arg, cnt, pct in profile.hot_instructions(compiler, top_n):
        a_str = "-" if arg is None else str(arg)
        lines.append(f"  {idx:2d}  {op:<14}  {a_str:>4}  {cnt:>10d}  {pct:6.2f}%")

    return "\n".join(lines)
