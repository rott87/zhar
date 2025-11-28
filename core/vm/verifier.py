"""Bytecode/IR Verifier за проверка преди изпълнение.

Verifier-ът проверява:
- Stack effects (pop от празен стек)
- Валидни индекси за locals/registers
- Типова съвместимост (ако има достатъчно информация)
"""

from typing import Any, Callable, Union
from .exceptions import ZharVmError, ZharSourceLocation
from ..bytecode import Code, Instruction


class VerificationError(ZharVmError):
    """Грешка при verification на bytecode."""

    def __init__(
        self,
        message: str,
        instruction_offset: int,
        instruction: Instruction | None = None,
    ):
        super().__init__(message)
        self.instruction_offset = instruction_offset
        self.instruction = instruction


class BytecodeVerifier:
    """Verifier за bytecode преди изпълнение."""

    def __init__(self):
        self.errors: list[VerificationError] = []

    def verify(self, code: Code) -> list[VerificationError]:
        """Верифицира bytecode и връща списък с грешки."""
        self.errors = []

        if not code.instrs:
            return self.errors

        # Симулиране на stack за проверка на stack effects
        stack_height = 0
        max_stack_height = 0

        # Информация за locals (ако има)
        num_locals = len(code.co_varnames) if hasattr(code, 'co_varnames') else 0

        for i, ins in enumerate(code.instrs):
            op = ins.op
            arg = ins.arg

            # Проверка на stack effects за всяка инструкция
            stack_effect = self._get_stack_effect(op, arg)

            # Проверка за underflow
            if stack_effect < 0 and abs(stack_effect) > stack_height:
                self.errors.append(
                    VerificationError(
                        f"Stack underflow при инструкция {op}: опит за pop на {abs(stack_effect)} елемента, "
                        f"но стека има само {stack_height}",
                        i,
                        ins,
                    )
                )
                continue

            # Актуализиране на stack height
            stack_height += stack_effect
            max_stack_height = max(max_stack_height, stack_height)

            # Проверка за валидни индекси
            if op in ("LOAD_FAST", "STORE_FAST") and arg is not None:
                if num_locals > 0 and (arg < 0 or arg >= num_locals):
                    self.errors.append(
                        VerificationError(
                            f"Invalid local index {arg} при инструкция {op}: "
                            f"очаква се индекс в диапазона [0, {num_locals})",
                            i,
                            ins,
                        )
                    )

            if op == "LOAD_CONST" and arg is not None:
                if arg < 0 or arg >= len(code.consts):
                    self.errors.append(
                        VerificationError(
                            f"Invalid constant index {arg} при инструкция LOAD_CONST: "
                            f"очаква се индекс в диапазона [0, {len(code.consts)})",
                            i,
                            ins,
                        )
                    )

            if op in ("LOAD_NAME", "STORE_NAME") and arg is not None:
                if arg < 0 or arg >= len(code.names):
                    self.errors.append(
                        VerificationError(
                            f"Invalid name index {arg} при инструкция {op}: "
                            f"очаква се индекс в диапазона [0, {len(code.names)})",
                            i,
                            ins,
                        )
                    )

            # Проверка за валидни jump targets
            if op in ("JUMP", "JUMP_IF_FALSE", "JUMP_IF_TRUE") and arg is not None:
                target = int(arg)
                if target < 0 or target >= len(code.instrs):
                    self.errors.append(
                        VerificationError(
                            f"Invalid jump target {target} при инструкция {op}: "
                            f"очаква се индекс в диапазона [0, {len(code.instrs)})",
                            i,
                            ins,
                        )
                    )

            # Проверка за CALL с валиден брой аргументи
            if op == "CALL" and arg is not None:
                nargs = int(arg)
                if nargs < 0:
                    self.errors.append(
                        VerificationError(
                            f"Invalid argument count {nargs} при инструкция CALL: "
                            f"броят аргументи не може да бъде отрицателен",
                            i,
                            ins,
                        )
                    )
                elif stack_height < nargs + 1:  # +1 за функцията
                    self.errors.append(
                        VerificationError(
                            f"Insufficient stack при CALL: опит за извикване с {nargs} аргумента, "
                            f"но стека има само {stack_height} елемента (трябват {nargs + 1})",
                            i,
                            ins,
                        )
                    )

        return self.errors

    def _get_stack_effect(self, op: str, arg: Any) -> int:
        """Връща stack effect на инструкцията (положително = push, отрицателно = pop)."""
        # Базови stack effects
        effects = {
            "LOAD_CONST": 1,
            "LOAD_NAME": 1,
            "LOAD_FAST": 1,
            "LOAD_ATTR": 0,  # pop obj, push attr
            "STORE_NAME": -1,
            "STORE_FAST": -1,
            "STORE_ATTR": -2,  # pop obj и value
            "BINARY_ADD": -1,  # pop 2, push 1
            "BINARY_SUB": -1,
            "BINARY_MUL": -1,
            "BINARY_DIV": -1,
            "BINARY_MOD": -1,
            "BINARY_POW": -1,
            "COMPARE_OP": -1,  # pop 2, push 1
            "UNARY_NOT": 0,  # pop 1, push 1
            "JUMP": 0,
            "JUMP_IF_FALSE": -1,  # pop condition
            "JUMP_IF_TRUE": -1,
            "CALL": lambda nargs: -nargs,  # pop nargs + function, push result
            "RETURN": -1,  # pop return value
            "PRINT": -1,
            "POP_TOP": -1,
            "DUP_TOP": 1,
            "BUILD_LIST": lambda count: -count + 1,  # pop count, push 1 list
            "BUILD_DICT": lambda count: -count * 2 + 1,  # pop count pairs, push 1 dict
            "GET_ITER": 0,  # pop 1, push 1 iterator
            "FOR_ITER": 0,  # pop/push iterator, push item
            "BINARY_SUBSCR": -1,  # pop obj и index, push item
            "STORE_SUBSCR": -3,  # pop obj, index, value
            "SLICE_SUBSCR": -2,  # pop obj и slice, push result
            "MAKE_FUNCTION": 0,  # push function
            "TERNARY": -2,  # pop condition, true_val, false_val, push result
        }

        effect: Union[int, Callable[[int], int], None] = effects.get(op)  # type: ignore[assignment]

        if effect is None:
            # Непозната инструкция - предполагаме че не променя стека
            return 0

        if callable(effect):
            # Динамичен effect базиран на arg
            if arg is not None:
                return effect(int(arg))
            return 0

        return effect

    def is_valid(self, code: Code) -> bool:
        """Проверява дали bytecode е валиден."""
        errors = self.verify(code)
        return len(errors) == 0


def verify_bytecode(code: Code) -> list[VerificationError]:
    """Helper функция за verification на bytecode."""
    verifier = BytecodeVerifier()
    return verifier.verify(code)
