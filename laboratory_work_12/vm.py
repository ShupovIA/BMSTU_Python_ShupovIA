"""vm.py — стековая виртуальная машина со встроенным профилировщиком (ЛР № 12, вариант 29).

Реализует:
    - плоский цикл исполнения 19 базовых инструкций;
    - проверку инварианта пустого стека при HALT;
    - профилирование (вариант 29): счётчик общего числа выполненных инструкций,
      статистику по кодам операций (op_counts) и по адресам инструкций (ip_counts)
      для формирования отчёта «горячих» инструкций.
"""

from dataclasses import dataclass, field

from compiler import Compiler

_UNSET = object()


class VMRuntimeError(RuntimeError):
    """Ошибка времени исполнения в стековой виртуальной машине."""


@dataclass
class ProfileStats:
    """Накопитель статистики профилирования исполнения байткода (вариант 29)."""

    total_executed: int = 0
    op_counts: dict[str, int] = field(default_factory=dict)
    ip_counts: dict[int, int] = field(default_factory=dict)

    def record(self, ip: int, op: str) -> None:
        """Учитывает один факт исполнения инструкции по адресу ip с кодом op."""
        self.total_executed += 1
        self.op_counts[op] = self.op_counts.get(op, 0) + 1
        self.ip_counts[ip] = self.ip_counts.get(ip, 0) + 1

    def hot_opcodes(self, top_n: int = 5) -> list[tuple[str, int, float]]:
        """Возвращает топ-N самых часто выполняемых кодов операций (op, count, %)."""
        if self.total_executed == 0:
            return []
        ordered = sorted(self.op_counts.items(), key=lambda kv: (-kv[1], kv[0]))
        return [
            (op, cnt, cnt / self.total_executed * 100.0)
            for op, cnt in ordered[:top_n]
        ]

    def hot_instructions(
        self, compiler: Compiler, top_n: int = 5
    ) -> list[tuple[int, str, int | None, int, float]]:
        """Возвращает топ-N «горячих» инструкций по адресам IP."""
        if self.total_executed == 0:
            return []
        ordered = sorted(self.ip_counts.items(), key=lambda kv: (-kv[1], kv[0]))
        result: list[tuple[int, str, int | None, int, float]] = []
        for idx, cnt in ordered[:top_n]:
            instr = compiler.code[idx]
            result.append(
                (idx, instr.op, instr.arg, cnt, cnt / self.total_executed * 100.0)
            )
        return result


def run(
    compiler: Compiler,
    output: list | None = None,
    profile: ProfileStats | None = None,
) -> list:
    """Исполняет скомпилированный байткод на стековой ВМ."""
    stack: list = []
    variables: list = [_UNSET] * len(compiler.names)
    code = compiler.code
    consts = compiler.consts
    index_to_name = {idx: name for name, idx in compiler.names.items()}
    ip = 0

    while ip < len(code):
        cur_ip = ip
        instr = code[cur_ip]
        ip += 1
        op, arg = instr.op, instr.arg

        if profile is not None:
            profile.record(cur_ip, op)

        if op == "LOAD_CONST":
            stack.append(consts[arg])
        elif op == "LOAD_VAR":
            val = variables[arg]
            if val is _UNSET:
                name = index_to_name.get(arg, f"#{arg}")
                raise VMRuntimeError(f"Чтение необъявленной переменной: {name}")
            stack.append(val)
        elif op == "STORE_VAR":
            variables[arg] = stack.pop()
        elif op == "UMINUS":
            stack.append(-stack.pop())
        elif op == "ADD":
            right = stack.pop()
            left = stack.pop()
            stack.append(left + right)
        elif op == "SUB":
            right = stack.pop()
            left = stack.pop()
            stack.append(left - right)
        elif op == "MUL":
            right = stack.pop()
            left = stack.pop()
            stack.append(left * right)
        elif op == "DIV":
            right = stack.pop()
            left = stack.pop()
            if right == 0:
                raise VMRuntimeError("Деление на ноль")
            stack.append(left / right)
        elif op == "EQ":
            right = stack.pop()
            left = stack.pop()
            stack.append(int(left == right))
        elif op == "NE":
            right = stack.pop()
            left = stack.pop()
            stack.append(int(left != right))
        elif op == "LT":
            right = stack.pop()
            left = stack.pop()
            stack.append(int(left < right))
        elif op == "LE":
            right = stack.pop()
            left = stack.pop()
            stack.append(int(left <= right))
        elif op == "GT":
            right = stack.pop()
            left = stack.pop()
            stack.append(int(left > right))
        elif op == "GE":
            right = stack.pop()
            left = stack.pop()
            stack.append(int(left >= right))
        elif op == "JUMP_IF_FALSE":
            if not stack.pop():
                ip = arg
        elif op in ("JUMP_FWD", "LOOP"):
            ip = arg
        elif op == "PRINT":
            val = stack.pop()
            if output is not None:
                output.append(val)
            else:
                print(val)
        elif op == "HALT":
            if stack:
                raise RuntimeError(
                    f"Нарушение инварианта стека: после HALT в стеке осталось {len(stack)} эл."
                )
            break
        else:
            raise RuntimeError(f"Неизвестная инструкция: {op}")

    return variables
