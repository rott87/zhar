"""ЖАР 1.8 - Професионален оптимизатор за байткод
Оптимизации като constant folding, dead code elimination, и instruction combining.
С поддръжка за статична типизация: inline-ване на функции, разгръщане на generics,
премахване на runtime проверки.
"""

from typing import Any, Dict, List, Optional

from .bytecode import Code, Instruction


class BytecodeOptimizer:
    """Оптимизатор за Zhar байткод."""

    def __init__(self):
        self.optimizations_enabled = {
            "constant_folding": True,
            "dead_code_elimination": True,
            "instruction_combining": True,
            "jump_optimization": True,
            "peephole": True,
            "function_inlining": True,  # Inline-ване на функции
            "generic_expansion": True,  # Разгръщане на generics
            "remove_runtime_checks": True,  # Премахване на runtime проверки
        }

    def optimize(self, code: Code) -> Code:
        """Прилага всички оптимизации върху байткод."""
        optimized_code = Code(
            consts=code.consts.copy(),
            names=code.names.copy(),
            instrs=code.instrs.copy(),
            argnames=code.argnames,
            name=code.name,
        )

        # Поредица от оптимизации
        if self.optimizations_enabled["constant_folding"]:
            optimized_code = self._constant_folding(optimized_code)

        if self.optimizations_enabled["peephole"]:
            optimized_code = self._peephole_optimizations(optimized_code)

        if self.optimizations_enabled["instruction_combining"]:
            optimized_code = self._combine_instructions(optimized_code)

        if self.optimizations_enabled["jump_optimization"]:
            optimized_code = self._optimize_jumps(optimized_code)

        if self.optimizations_enabled["dead_code_elimination"]:
            optimized_code = self._eliminate_dead_code(optimized_code)

        if self.optimizations_enabled["function_inlining"] and hasattr(
            self, '_inline_functions'
        ):
            optimized_code = self._inline_functions(optimized_code)

        if self.optimizations_enabled["remove_runtime_checks"] and hasattr(
            self, '_remove_runtime_checks'
        ):
            optimized_code = self._remove_runtime_checks(optimized_code)

        return optimized_code

    def _constant_folding(self, code: Code) -> Code:
        """Constant folding - изчислява константни изрази по време на компилация."""
        new_instrs = []
        i = 0

        while i < len(code.instrs):
            instr = code.instrs[i]

            # Търси pattern: LOAD_CONST, LOAD_CONST, BINARY_OP
            if (
                i + 2 < len(code.instrs)
                and instr.op == "LOAD_CONST"
                and code.instrs[i + 1].op == "LOAD_CONST"
                and code.instrs[i + 2].op.startswith("BINARY_")
                and instr.arg is not None
                and code.instrs[i + 1].arg is not None
            ):
                arg1 = instr.arg
                arg2 = code.instrs[i + 1].arg
                assert arg1 is not None and arg2 is not None  # type narrowing
                const1 = code.consts[arg1]
                const2 = code.consts[arg2]
                op = code.instrs[i + 2].op

                # Опит за изчисляване
                try:
                    result = self._evaluate_binary_op(const1, const2, op)
                    if result is not None:
                        # Добави новата константа
                        if result not in code.consts:
                            code.consts.append(result)
                        const_idx = code.consts.index(result)

                        # Замени с една LOAD_CONST инструкция
                        new_instrs.append(Instruction("LOAD_CONST", const_idx))
                        i += 3  # Пропусни трите инструкции
                        continue
                except Exception:
                    pass

            new_instrs.append(instr)
            i += 1

        code.instrs = new_instrs
        return code

    def _evaluate_binary_op(self, a: Any, b: Any, op: str) -> Any:
        """Изчислява бинарна операция между константи."""
        try:
            if op == "BINARY_ADD":
                return a + b
            elif op == "BINARY_SUB":
                return a - b
            elif op == "BINARY_MUL":
                return a * b
            elif op == "BINARY_DIV":
                return a / b if b != 0 else None
            elif op == "BINARY_MOD":
                return a % b if b != 0 else None
            elif op == "BINARY_POW":
                # Ограничи степенуването за да избегнем много големи числа
                if (
                    isinstance(a, (int, float))
                    and isinstance(b, (int, float))
                    and abs(b) <= 100
                ):
                    return a**b
        except Exception:
            pass
        return None

    def _peephole_optimizations(self, code: Code) -> Code:
        """Peephole оптимизации - малки локални подобрения."""
        new_instrs = []
        i = 0

        while i < len(code.instrs):
            instr = code.instrs[i]

            # LOAD_CONST 0, BINARY_ADD -> NOP (добавяне на 0)
            if (
                i + 2 < len(code.instrs)
                and instr.op == "LOAD_CONST"
                and instr.arg is not None
                and code.consts[instr.arg] == 0
                and code.instrs[i + 1].op.startswith("LOAD_")
                and code.instrs[i + 2].op == "BINARY_ADD"
            ):
                # Запази само втората стойност
                new_instrs.append(code.instrs[i + 1])
                i += 3
                continue

            # LOAD_CONST 1, BINARY_MUL -> NOP (умножение по 1)
            if (
                i + 2 < len(code.instrs)
                and instr.op == "LOAD_CONST"
                and instr.arg is not None
                and code.consts[instr.arg] == 1
                and code.instrs[i + 1].op.startswith("LOAD_")
                and code.instrs[i + 2].op == "BINARY_MUL"
            ):
                # Запази само втората стойност
                new_instrs.append(code.instrs[i + 1])
                i += 3
                continue

            # DUP_TOP, POP_TOP -> NOP
            if (
                i + 1 < len(code.instrs)
                and instr.op == "DUP_TOP"
                and code.instrs[i + 1].op == "POP_TOP"
            ):
                i += 2
                continue

            new_instrs.append(instr)
            i += 1

        code.instrs = new_instrs
        return code

    def _combine_instructions(self, code: Code) -> Code:
        """Комбинира чести patterns от инструкции."""
        new_instrs = []
        i = 0

        while i < len(code.instrs):
            instr = code.instrs[i]

            # LOAD_CONST, STORE_NAME -> STORE_CONST_NAME (custom optimization)
            if (
                i + 1 < len(code.instrs)
                and instr.op == "LOAD_CONST"
                and code.instrs[i + 1].op == "STORE_NAME"
            ):
                # За простота, запазваме оригиналните инструкции
                # В по-сложен VM бихме създали нови combined инструкции
                new_instrs.append(instr)
                new_instrs.append(code.instrs[i + 1])
                i += 2
                continue

            new_instrs.append(instr)
            i += 1

        code.instrs = new_instrs
        return code

    def _optimize_jumps(self, code: Code) -> Code:
        """Оптимизира jump инструкции."""
        # Намери всички jump targets
        jump_targets = set()
        for instr in code.instrs:
            if instr.op in ("JUMP", "JUMP_IF_FALSE"):
                if instr.arg is not None:
                    jump_targets.add(instr.arg)

        # Премахни инструкции които са недостижими след unconditional jump
        new_instrs = []
        i = 0

        while i < len(code.instrs):
            instr = code.instrs[i]
            new_instrs.append(instr)

            # Ако е unconditional jump и следващата инструкция не е jump target
            if (
                instr.op == "JUMP"
                and i + 1 < len(code.instrs)
                and (i + 1) not in jump_targets
            ):
                # Пропусни инструкции до следващия jump target
                i += 1
                while i < len(code.instrs) and i not in jump_targets:
                    i += 1
                i -= 1  # Ще се увеличи в края на loop-а

            i += 1

        # Обнови jump addresses ако са се променили
        code.instrs = new_instrs
        return code

    def _eliminate_dead_code(self, code: Code) -> Code:
        """Премахва недостижим код."""
        # За простота, само премахваме очевидно мъртъв код
        # В пълна имплементация би трябвало да правим data flow анализ

        reachable = set()
        to_visit = [0]  # Започваме от първата инструкция

        while to_visit:
            pos = to_visit.pop()
            if pos in reachable or pos >= len(code.instrs):
                continue

            reachable.add(pos)
            instr = code.instrs[pos]

            # Добави следващите позиции
            if instr.op == "JUMP":
                if instr.arg is not None and instr.arg < len(code.instrs):
                    to_visit.append(instr.arg)
            elif instr.op == "JUMP_IF_FALSE":
                to_visit.append(pos + 1)  # Fall through
                if instr.arg is not None and instr.arg < len(code.instrs):
                    to_visit.append(instr.arg)
            elif instr.op != "RETURN":
                to_visit.append(pos + 1)  # Обикновена инструкция

        # Създай нов списък само с достижимите инструкции
        new_instrs: List[Instruction] = []
        old_to_new: Dict[int, int] = {}

        for i, instr in enumerate(code.instrs):
            if i in reachable:
                old_to_new[i] = len(new_instrs)
                new_instrs.append(instr)

        # Обнови jump адресите
        for instr in new_instrs:
            if instr.op in ("JUMP", "JUMP_IF_FALSE"):
                if instr.arg is not None and instr.arg in old_to_new:
                    instr.arg = old_to_new[instr.arg]

        code.instrs = new_instrs
        return code


class InstructionCache:
    """Кеш за често използвани инструкции."""

    def __init__(self, max_size: int = 1000):
        self.cache: dict[str, Any] = {}
        self.max_size = max_size
        self.hit_count = 0
        self.miss_count = 0

    def get(self, key: str) -> Any | None:
        """Търси в кеша."""
        if key in self.cache:
            self.hit_count += 1
            return self.cache[key]
        else:
            self.miss_count += 1
            return None

    def put(self, key: str, value: Any):
        """Добавя в кеша."""
        if len(self.cache) >= self.max_size:
            # LRU eviction (опростено)
            oldest_key = next(iter(self.cache))
            del self.cache[oldest_key]

        self.cache[key] = value

    def clear(self):
        """Изчиства кеша."""
        self.cache.clear()
        self.hit_count = 0
        self.miss_count = 0

    def get_stats(self) -> dict[str, Any]:
        """Статистики на кеша."""
        total = self.hit_count + self.miss_count
        hit_rate = self.hit_count / total if total > 0 else 0
        return {
            "size": len(self.cache),
            "hit_count": self.hit_count,
            "miss_count": self.miss_count,
            "hit_rate": hit_rate,
        }


class ProfileData:
    """Събира профилиращи данни за изпълнението."""

    def __init__(self):
        self.instruction_counts: dict[str, int] = {}
        self.function_calls: dict[str, int] = {}
        self.execution_time: float = 0.0
        self.total_instructions: int = 0

    def record_instruction(self, op: str):
        """Записва изпълнена инструкция."""
        self.instruction_counts[op] = self.instruction_counts.get(op, 0) + 1
        self.total_instructions += 1

    def record_function_call(self, name: str):
        """Записва извикване на функция."""
        self.function_calls[name] = self.function_calls.get(name, 0) + 1

    def get_hottest_instructions(self, limit: int = 10) -> list[tuple[str, int]]:
        """Връща най-често използваните инструкции."""
        return sorted(
            self.instruction_counts.items(), key=lambda x: x[1], reverse=True
        )[:limit]

    def get_report(self) -> str:
        """Генерира профилиращ доклад."""
        lines = [
            "=== Профилиращ доклад ===",
            f"Общо инструкции: {self.total_instructions}",
            f"Време за изпълнение: {self.execution_time:.3f}s",
            (
                f"Инструкции/секунда: {self.total_instructions/self.execution_time:.0f}"
                if self.execution_time > 0
                else "Инструкции/секунда: N/A"
            ),
            "",
            "Най-чести инструкции:",
        ]

        for op, count in self.get_hottest_instructions():
            percentage = (count / self.total_instructions) * 100
            lines.append(f"  {op:<20} {count:>8} ({percentage:>5.1f}%)")

        if self.function_calls:
            lines.extend(["", "Извиквания на функции:"])
            for name, count in sorted(
                self.function_calls.items(), key=lambda x: x[1], reverse=True
            )[:10]:
                lines.append(f"  {name:<20} {count:>8}")

        return "\n".join(lines)

    def _inline_functions(self, code: Code) -> Code:
        """
        Inline-ва малки функции (до 10 инструкции) за по-добра производителност.
        Типовете трябва да са известни при компилация.
        """
        try:
            from .static_type_checker import InlineOptimizer, StaticTypeChecker

            # Създай type checker и inline optimizer
            type_checker = StaticTypeChecker(strict=True)
            inline_optimizer = InlineOptimizer(type_checker)

            # Извлечи функциите от consts
            function_map: Dict[str, Code] = {}
            for const in code.consts:
                if isinstance(const, Code) and const.name and const.name != "<module>":
                    function_map[const.name] = const

            # Приложи inline оптимизация
            return inline_optimizer.optimize(code, function_map)
        except ImportError:
            # Ако модулът не е наличен, връщаме кода непроменен
            return code

    def _remove_runtime_checks(self, code: Code) -> Code:
        """
        Премахва runtime проверки, които могат да се направят при компилация.
        Използва типова информация от статичната типизация.
        """
        try:
            from .static_type_checker import RuntimeCheckRemover, StaticTypeChecker

            # Създай type checker и runtime check remover
            type_checker = StaticTypeChecker(strict=True)
            check_remover = RuntimeCheckRemover(type_checker)

            # Приложи оптимизация
            return check_remover.optimize(code)
        except ImportError:
            # Ако модулът не е наличен, връщаме кода непроменен
            return code


# Глобални инстанции
bytecode_optimizer = BytecodeOptimizer()
instruction_cache = InstructionCache()

# Alias за обратна съвместимост със старите тестове
# Някои тестове очакват Optimizer вместо BytecodeOptimizer
Optimizer = BytecodeOptimizer
