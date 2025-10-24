#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
vm.py — Стекова виртуална машина за байткода на ЖАР.

Съвместимо с:
 - bytecode.py (Opcode, Instruction, CodeObject, encode_compare)
 - compiler.py (генерира CodeObject-и и CALL инструкции)
Версия: v0.1 (минимална, разширяема)

Ограничения:
 - Няма пълна поддръжка на try/except/ finally (SETUP_EXCEPT/END_FINALLY са TODO).
 - CALL: позиционни аргументи; именованите се подават като един dict (ако има).
 - Няма генератори/async.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple, Callable

from bytecode import CodeObject, Instruction, Opcode

# ============== Помощни структури ==============

@dataclass
class Frame:
    code: CodeObject
    globals: Dict[str, Any]
    locals: List[Any]             # индексируемо по varnames
    stack: List[Any] = field(default_factory=list)
    pc: int = 0                   # program counter

    def __repr__(self) -> str:
        return f"<Frame {self.code.name} pc={self.pc} stack={self.stack} locals={self.locals}>"


class Function:
    """
    Изпълним обект на ЖАР функция: държи CodeObject + глобален обхват (closure-машап за v0.1).
    В този минимален вариант броим, че първите N имена във varnames са параметрите.
    """
    def __init__(self, code: CodeObject, globals: Dict[str, Any]):
        self.code = code
        self.globals = globals
        # Евристика: приемаме, че броят параметри е броят varnames при дефиниция на функцията
        # В компилатора първо се добавят имената на параметрите, след което евентуално локали.
        # Тъй като нямаме метаданни, ще приемем че позиционните аргументи запълват първите k varnames.
        self.param_index_map = {name: i for i, name in enumerate(self.code.varnames)}

    def __call__(self, *args, **kwargs):
        # позволява извикване от Python при нужда
        vm = VM()
        return vm.call_function(self, list(args), kwargs)

    def __repr__(self) -> str:
        return f"<Function {self.code.name}({', '.join(self.code.varnames)})>"


# ============== Декодиране на сравнения ==============

COMPARE_DECODE = {
    0: "LT", 1: "LE", 2: "GT", 3: "GE", 4: "EQ",
    5: "NE", 6: "IN", 7: "NOT_IN", 8: "IS", 9: "IS_NOT",
}

def apply_compare(opcode_arg: int, a: Any, b: Any) -> bool:
    kind = COMPARE_DECODE.get(opcode_arg)
    if kind is None:
        raise RuntimeError(f"Непознат COMPARE_OP код: {opcode_arg}")
    if kind == "LT": return a < b
    if kind == "LE": return a <= b
    if kind == "GT": return a > b
    if kind == "GE": return a >= b
    if kind == "EQ": return a == b
    if kind == "NE": return a != b
    if kind == "IN": return a in b
    if kind == "NOT_IN": return a not in b
    if kind == "IS": return a is b
    if kind == "IS_NOT": return a is not b
    raise RuntimeError(f"Неподдържан COMPARE_OP: {kind}")


# ============== Виртуална машина ==============

class VM:
    def __init__(self):
        self.frames: List[Frame] = []
        self.return_value: Any = None

    # ---------- Публичен API ----------

    def run_code(self, code: CodeObject, globals: Optional[Dict[str, Any]] = None) -> Any:
        """
        Стартира CodeObject като модул (<module>).
        """
        g = globals if globals is not None else {}
        # в globals слагаме вградените неща ако желаем (напр. len, print) — тук ще ползваме само вътрешен PRINT
        frame = Frame(code=code, globals=g, locals=[None] * len(code.varnames))
        self.frames.append(frame)
        try:
            self.execute_frame(frame)
        finally:
            self.frames.pop()
        return self.return_value

    def call_function(self, func: Function, args: List[Any], kwargs: Dict[str, Any]) -> Any:
        """
        Извиква ЖАР функция от Python (или вътрешно от VM).
        """
        callee_co = func.code
        locals_size = max(1, len(callee_co.varnames))
        new_frame = Frame(code=callee_co, globals=func.globals, locals=[None] * locals_size)
        # позиционни: запълват първите позиции
        for i, v in enumerate(args):
            if i < len(new_frame.locals):
                new_frame.locals[i] = v
        # именовани: ако името съществува във varnames, запиши
        for k, v in kwargs.items():
            try:
                idx = callee_co.varnames.index(k)
                if idx < len(new_frame.locals):
                    new_frame.locals[idx] = v
            except ValueError:
                # непознато име — игнор или грешка; засега игнорираме за v0.1
                pass

        self.frames.append(new_frame)
        try:
            self.execute_frame(new_frame)
            return self.return_value
        finally:
            self.frames.pop()

    # ---------- Вътрешно изпълнение ----------

    @property
    def frame(self) -> Frame:
        return self.frames[-1]

    def execute_frame(self, frame: Frame) -> None:
        code = frame.code
        bc = code.bytecode
        st = frame.stack

        while frame.pc < len(bc):
            ins = bc[frame.pc]
            frame.pc += 1
            op = ins.op
            arg = ins.arg

            # ---- Стекови операции ----
            if op is Opcode.NOP:
                continue
            elif op is Opcode.POP:
                st.pop()
            elif op is Opcode.DUP:
                st.append(st[-1])
            elif op is Opcode.SWAP:
                a = st.pop(); b = st.pop(); st.append(a); st.append(b)

            # ---- Константи и имена ----
            elif op is Opcode.LOAD_CONST:
                st.append(code.consts[arg])
            elif op is Opcode.LOAD_NAME:
                name = code.names[arg]
                st.append(frame.globals.get(name))
            elif op is Opcode.STORE_NAME:
                name = code.names[arg]
                frame.globals[name] = st.pop()
            elif op is Opcode.LOAD_FAST:
                st.append(frame.locals[arg])
            elif op is Opcode.STORE_FAST:
                frame.locals[arg] = st.pop()
            elif op is Opcode.LOAD_GLOBAL:
                name = code.names[arg]
                st.append(frame.globals.get(name))
            elif op is Opcode.STORE_GLOBAL:
                name = code.names[arg]
                frame.globals[name] = st.pop()

            # ---- Атрибути и индекси ----
            elif op is Opcode.LOAD_ATTR:
                obj = st.pop()
                name = code.names[arg]
                # опит за атрибут, fallback към dict достъп
                if hasattr(obj, name):
                    st.append(getattr(obj, name))
                elif isinstance(obj, dict):
                    st.append(obj[name])
                else:
                    # ще опитаме __getitem__ с име
                    try:
                        st.append(obj[name])  # type: ignore
                    except Exception as e:
                        raise RuntimeError(f"Невалиден достъп до атрибут {name!r} за {obj!r}: {e}")
            elif op is Opcode.STORE_ATTR:
                val = st.pop()
                obj = st.pop()
                name = code.names[arg]
                if hasattr(obj, name):
                    setattr(obj, name, val)
                elif isinstance(obj, dict):
                    obj[name] = val
                else:
                    try:
                        obj[name] = val  # type: ignore
                    except Exception as e:
                        raise RuntimeError(f"Невалиден запис в атрибут {name!r}: {e}")
            elif op is Opcode.LOAD_INDEX:
                idx = st.pop()
                obj = st.pop()
                st.append(obj[idx])
            elif op is Opcode.STORE_INDEX:
                val = st.pop()
                idx = st.pop()
                obj = st.pop()
                obj[idx] = val

            # ---- Колекции ----
            elif op is Opcode.BUILD_LIST:
                n = arg
                items = st[-n:] if n else []
                del st[-n:]
                st.append(list(items))
            elif op is Opcode.BUILD_TUPLE:
                n = arg
                items = st[-n:] if n else []
                del st[-n:]
                st.append(tuple(items))
            elif op is Opcode.BUILD_DICT:
                n = arg
                d = {}
                # на стека са (k1, v1, k2, v2, ...); събрани преди това
                items = st[-(2 * n):] if n else []
                del st[-(2 * n):]
                for i in range(0, len(items), 2):
                    k = items[i]; v = items[i + 1]
                    d[k] = v
                st.append(d)

            # ---- Унарни ----
            elif op is Opcode.UNARY_POS:
                st.append(+st.pop())
            elif op is Opcode.UNARY_NEG:
                st.append(-st.pop())
            elif op is Opcode.UNARY_NOT:
                st.append(not st.pop())
            elif op is Opcode.UNARY_INV:
                st.append(~st.pop())

            # ---- Бинарни ----
            elif op is Opcode.BINARY_ADD:
                b = st.pop(); a = st.pop(); st.append(a + b)
            elif op is Opcode.BINARY_SUB:
                b = st.pop(); a = st.pop(); st.append(a - b)
            elif op is Opcode.BINARY_MUL:
                b = st.pop(); a = st.pop(); st.append(a * b)
            elif op is Opcode.BINARY_DIV:
                b = st.pop(); a = st.pop(); st.append(a / b)
            elif op is Opcode.BINARY_FLOORDIV:
                b = st.pop(); a = st.pop(); st.append(a // b)
            elif op is Opcode.BINARY_MOD:
                b = st.pop(); a = st.pop(); st.append(a % b)
            elif op is Opcode.BINARY_POW:
                b = st.pop(); a = st.pop(); st.append(a ** b)
            elif op is Opcode.BINARY_AND:
                b = st.pop(); a = st.pop(); st.append(a & b if _is_bitwise(a, b) else (a and b))
            elif op is Opcode.BINARY_OR:
                b = st.pop(); a = st.pop(); st.append(a | b if _is_bitwise(a, b) else (a or b))
            elif op is Opcode.BINARY_XOR:
                b = st.pop(); a = st.pop(); st.append(a ^ b)
            elif op is Opcode.BINARY_SHL:
                b = st.pop(); a = st.pop(); st.append(a << b)
            elif op is Opcode.BINARY_SHR:
                b = st.pop(); a = st.pop(); st.append(a >> b)

            # ---- Сравнения ----
            elif op is Opcode.COMPARE_OP:
                b = st.pop(); a = st.pop()
                st.append(apply_compare(arg, a, b))

            # ---- Поток ----
            elif op is Opcode.JUMP:
                frame.pc = arg
            elif op is Opcode.JUMP_IF_TRUE:
                cond = st.pop()
                if bool(cond):
                    frame.pc = arg
            elif op is Opcode.JUMP_IF_FALSE:
                cond = st.pop()
                if not bool(cond):
                    frame.pc = arg

            # ---- Функции/викане ----
            elif op is Opcode.MAKE_FUNC:
                # consts[arg] трябва да е CodeObject
                co_obj = code.consts[arg]
                if not isinstance(co_obj, CodeObject):
                    raise RuntimeError("MAKE_FUNC очаква CodeObject в пул от константи")
                fn = Function(co_obj, frame.globals)
                st.append(fn)
            elif op is Opcode.CALL:
                # arg: (argc<<16) | kwargc
                argc = (arg >> 16) & 0xFFFF
                kwargc = arg & 0xFFFF
                # Приемаме: ако kwargc > 0, на върха има 1 dict с именованите (вж. бележката в началото).
                kwargs = {}
                if kwargc > 0:
                    kwargs = st.pop()
                    if not isinstance(kwargs, dict):
                        raise RuntimeError("CALL очаква dict за именовани аргументи на върха на стека")
                # позиционни аргументи (последни върху стека)
                args_values = st[-argc:] if argc else []
                del st[-argc:]
                # функция
                func_obj = st.pop()
                # Викаме
                result = self._call_object(func_obj, args_values, kwargs)
                st.append(result)
            elif op is Opcode.RETURN:
                self.return_value = st.pop() if st else None
                return
            elif op is Opcode.POP_BLOCK:
                # структурни блокове за бъдеща обработка на изключения/цикли — игнорираме в v0.1
                pass

            # ---- Изключения (TODO) ----
            elif op is Opcode.RAISE:
                exc = st.pop()
                raise _wrap_exception(exc)
            elif op is Opcode.SETUP_EXCEPT:
                # TODO: нужна е таблица от блокове; за v0.1 не се поддържа
                raise NotImplementedError("SETUP_EXCEPT не е имплементиран в v0.1")
            elif op is Opcode.END_FINALLY:
                # TODO
                raise NotImplementedError("END_FINALLY не е имплементиран в v0.1")

            # ---- Разни ----
            elif op is Opcode.PRINT:
                val = st.pop()
                print(val)
            else:
                raise RuntimeError(f"Неподдържан опкод: {op}")

    # ---- Вътрешни помощници ----

    def _call_object(self, func_obj: Any, args: List[Any], kwargs: Dict[str, Any]) -> Any:
        # ЖАР функция
        if isinstance(func_obj, Function):
            return self.call_function(func_obj, args, kwargs)
        # Python callable — позволяваме директно извикване (полезно за вградени)
        if callable(func_obj):
            return func_obj(*args, **kwargs)
        raise RuntimeError(f"Обектът не е извикваем: {func_obj!r}")


# ============== Помощни функции ==============

def _is_bitwise(a: Any, b: Any) -> bool:
    # ако и двата са цели числа -> битова операция
    return isinstance(a, int) and isinstance(b, int)


def _wrap_exception(exc: Any) -> Exception:
    if isinstance(exc, Exception):
        return exc
    return RuntimeError(f"Raising non-exception: {exc!r}")


# ============== Локален тест ==============

if __name__ == "__main__":
    # Малка проверка: 40+2, print, return
    from bytecode import CodeObject, Opcode
    co = CodeObject(name="<demo>", filename="demo.zhar")
    co.emit_load_const(40, lineno=1)
    co.emit_load_const(2, lineno=1)
    co.emit(Opcode.BINARY_ADD, lineno=1)
    co.emit_store_fast("a", lineno=1)

    co.emit_load_fast("a", lineno=2)
    co.emit(Opcode.PRINT, lineno=2)

    co.emit_load_fast("a", lineno=3)
    co.emit_return(lineno=3)

    co.verify_stack()

    vm = VM()
    result = vm.run_code(co)
    print("VM return:", result)
