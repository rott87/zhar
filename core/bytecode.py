#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bytecode.py — Байткод формат и утилити за VM на езика ЖАР.

Главни обекти:
 - Opcode: енумиран списък с инструкции и стабилен стек-ефект
 - Instruction: опкод + незнаков аргумент (int) + позиция (lineno)
 - CodeObject: контейнер за инструкции и таблици (константи, имена, varnames)
 - Assembler API: удобни emit_* методи за генератора (compiler.py)
 - Верификатор: проверка на стек-ефекта за всеки basic block
 - Дисасемблер: човеко-четим печат
 - Сериализация: прост двоичен формат с магия `ZBC1` (версия 1)

Съвместимост:
 - Python 3.10+
 - Лиценз: MIT (или вътрешен за проекта)

Забележка:
 - Аргументите на инструкциите са 32-битови без знак (0..2**32-1).
 - Скоковете използват bytecode индекс (индекс на инструкция).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any, Dict, Iterable, List, Optional, Tuple, Union
import io
import struct


# =========================
# Опкодове и стек-ефект
# =========================

class Opcode(Enum):
    # --- Стекови операции ---
    NOP         = auto()   # няма ефект
    POP         = auto()   # pop T
    DUP         = auto()   # dup T
    SWAP        = auto()   # swap T1,T2

    # --- Константи и имена ---
    LOAD_CONST  = auto()   # push const[idx]
    LOAD_NAME   = auto()   # push env[name_idx]
    STORE_NAME  = auto()   # env[name_idx] = pop()
    LOAD_FAST   = auto()   # push locals[var_idx]
    STORE_FAST  = auto()   # locals[var_idx] = pop()
    LOAD_GLOBAL = auto()   # push globals[name_idx]
    STORE_GLOBAL= auto()   # globals[name_idx] = pop()

    # --- Атрибути и индекси ---
    LOAD_ATTR   = auto()   # obj.attr(name_idx)
    STORE_ATTR  = auto()   # obj.attr(name_idx) = value
    LOAD_INDEX  = auto()   # obj[index]
    STORE_INDEX = auto()   # obj[index] = value

    # --- Литерали за колекции ---
    BUILD_LIST  = auto()   # pop N -> list
    BUILD_TUPLE = auto()   # pop N -> tuple
    BUILD_DICT  = auto()   # pop 2N (k,v) -> dict

    # --- Аритметика / логика ---
    UNARY_POS   = auto()
    UNARY_NEG   = auto()
    UNARY_NOT   = auto()
    UNARY_INV   = auto()   # битов not (~)

    BINARY_ADD  = auto()
    BINARY_SUB  = auto()
    BINARY_MUL  = auto()
    BINARY_DIV  = auto()
    BINARY_FLOORDIV = auto()
    BINARY_MOD  = auto()
    BINARY_POW  = auto()
    BINARY_AND  = auto()   # логическо/битово според тип
    BINARY_OR   = auto()
    BINARY_XOR  = auto()
    BINARY_SHL  = auto()
    BINARY_SHR  = auto()

    # --- Сравнения ---
    COMPARE_OP  = auto()   # arg: код на сравнение (LT/LE/GT/GE/EQ/NE/IN/NOT_IN/IS/IS_NOT)

    # --- Управление на поток ---
    JUMP        = auto()   # безусловен скок към idx
    JUMP_IF_TRUE= auto()   # pop cond; ако True -> idx
    JUMP_IF_FALSE=auto()   # pop cond; ако False -> idx

    # --- Функции / повиквания ---
    CALL        = auto()   # arg: (argc<<16) | kwargc
    RETURN      = auto()   # pop -> return
    MAKE_FUNC   = auto()   # arg: code_idx в const; pop defaults/closure според flags
    POP_BLOCK   = auto()   # за try/loop рамки (VM структурно)

    # --- Изключения (минимум) ---
    RAISE       = auto()   # pop exc
    SETUP_EXCEPT= auto()   # arg: handler_target idx
    END_FINALLY = auto()   # вътрешно в VM

    # --- Разни ---
    PRINT       = auto()   # pop -> print (временно за дебъг)


# Стек-ефект по опкод: (попове, пушове).
# За опкодове със сложна семантика използваме lambda според аргумента.
STACK_EFFECT: Dict[Opcode, Union[Tuple[int, int], callable]] = {
    Opcode.NOP:           (0, 0),
    Opcode.POP:           (1, 0),
    Opcode.DUP:           (1, 2),
    Opcode.SWAP:          (2, 2),

    Opcode.LOAD_CONST:    (0, 1),
    Opcode.LOAD_NAME:     (0, 1),
    Opcode.STORE_NAME:    (1, 0),
    Opcode.LOAD_FAST:     (0, 1),
    Opcode.STORE_FAST:    (1, 0),
    Opcode.LOAD_GLOBAL:   (0, 1),
    Opcode.STORE_GLOBAL:  (1, 0),

    Opcode.LOAD_ATTR:     (1, 1),  # obj -> value
    Opcode.STORE_ATTR:    (2, 0),  # obj, value
    Opcode.LOAD_INDEX:    (2, 1),  # obj, idx -> value
    Opcode.STORE_INDEX:   (3, 0),  # obj, idx, value

    Opcode.BUILD_LIST:    lambda arg: (arg, 1),
    Opcode.BUILD_TUPLE:   lambda arg: (arg, 1),
    Opcode.BUILD_DICT:    lambda arg: (2 * arg, 1),

    Opcode.UNARY_POS:     (1, 1),
    Opcode.UNARY_NEG:     (1, 1),
    Opcode.UNARY_NOT:     (1, 1),
    Opcode.UNARY_INV:     (1, 1),

    Opcode.BINARY_ADD:    (2, 1),
    Opcode.BINARY_SUB:    (2, 1),
    Opcode.BINARY_MUL:    (2, 1),
    Opcode.BINARY_DIV:    (2, 1),
    Opcode.BINARY_FLOORDIV:(2, 1),
    Opcode.BINARY_MOD:    (2, 1),
    Opcode.BINARY_POW:    (2, 1),
    Opcode.BINARY_AND:    (2, 1),
    Opcode.BINARY_OR:     (2, 1),
    Opcode.BINARY_XOR:    (2, 1),
    Opcode.BINARY_SHL:    (2, 1),
    Opcode.BINARY_SHR:    (2, 1),

    Opcode.COMPARE_OP:    (2, 1),

    Opcode.JUMP:          (0, 0),
    Opcode.JUMP_IF_TRUE:  (1, 0),
    Opcode.JUMP_IF_FALSE: (1, 0),

    Opcode.CALL:          lambda arg: ((arg >> 16) + (arg & 0xFFFF) + 1, 1),  # func + args + kwargs-dict? (минимум)
    Opcode.RETURN:        (1, 0),
    Opcode.MAKE_FUNC:     (0, 1),
    Opcode.POP_BLOCK:     (0, 0),

    Opcode.RAISE:         (1, 0),
    Opcode.SETUP_EXCEPT:  (0, 0),
    Opcode.END_FINALLY:   (0, 0),

    Opcode.PRINT:         (1, 0),
}


# =========================
# Инструкция
# =========================

@dataclass(slots=True)
class Instruction:
    op: Opcode
    arg: int = 0
    lineno: int = 0  # за дебъг, 0 ако е неизвестен

    def __post_init__(self):
        if self.arg is None:
            self.arg = 0
        if self.arg < 0 or self.arg > 0xFFFFFFFF:
            raise ValueError("arg трябва да е 0..2**32-1")

    def stack_effect(self) -> Tuple[int, int]:
        eff = STACK_EFFECT[self.op]
        if callable(eff):
            return eff(self.arg)
        return eff

    def __repr__(self) -> str:
        return f"Instruction({self.op.name}, {self.arg}, ln={self.lineno})"


# =========================
# CodeObject — контейнер
# =========================

MAGIC = b"ZBC1"      # Zhar ByteCode v1
FORMAT_VERSION = 1   # за бъдеща съвместимост

@dataclass(slots=True)
class CodeObject:
    name: str = "<module>"
    filename: str = "<stdin>"
    flags: int = 0  # резервиран флагов битсет (примерно за async/generator)
    consts: List[Any] = field(default_factory=list)      # пул от константи; може да съдържа вложени CodeObject
    names: List[str] = field(default_factory=list)       # глобални/атрибути
    varnames: List[str] = field(default_factory=list)    # локални
    bytecode: List[Instruction] = field(default_factory=list)
    firstlineno: int = 1
    lnotab: List[Tuple[int, int]] = field(default_factory=list)  # (byte_idx_delta, line_delta)
    exc_table: List[Tuple[int, int, int]] = field(default_factory=list)
    # формат на exc_table: (start_idx, end_idx, handler_idx)

    # --- Удобни асемблерни методи ---
    def add_const(self, value: Any) -> int:
        try:
            return self.consts.index(value)
        except ValueError:
            self.consts.append(value)
            return len(self.consts) - 1

    def add_name(self, name: str) -> int:
        try:
            return self.names.index(name)
        except ValueError:
            self.names.append(name)
            return len(self.names) - 1

    def add_var(self, name: str) -> int:
        try:
            return self.varnames.index(name)
        except ValueError:
            self.varnames.append(name)
            return len(self.varnames) - 1

    def emit(self, op: Opcode, arg: int = 0, lineno: Optional[int] = None) -> int:
        insn = Instruction(op, arg, self._resolve_lineno(lineno))
        self.bytecode.append(insn)
        return len(self.bytecode) - 1

    def _resolve_lineno(self, lineno: Optional[int]) -> int:
        if lineno is None:
            return self.bytecode[-1].lineno if self.bytecode else self.firstlineno
        return lineno

    # Често ползвани емитъри
    def emit_load_const(self, value: Any, lineno: Optional[int] = None) -> int:
        idx = self.add_const(value)
        return self.emit(Opcode.LOAD_CONST, idx, lineno)

    def emit_load_name(self, name: str, lineno: Optional[int] = None) -> int:
        idx = self.add_name(name)
        return self.emit(Opcode.LOAD_NAME, idx, lineno)

    def emit_store_name(self, name: str, lineno: Optional[int] = None) -> int:
        idx = self.add_name(name)
        return self.emit(Opcode.STORE_NAME, idx, lineno)

    def emit_load_fast(self, var: str, lineno: Optional[int] = None) -> int:
        idx = self.add_var(var)
        return self.emit(Opcode.LOAD_FAST, idx, lineno)

    def emit_store_fast(self, var: str, lineno: Optional[int] = None) -> int:
        idx = self.add_var(var)
        return self.emit(Opcode.STORE_FAST, idx, lineno)

    def emit_jump(self, target_idx: int, lineno: Optional[int] = None) -> int:
        return self.emit(Opcode.JUMP, target_idx, lineno)

    def emit_jump_if_true(self, target_idx: int, lineno: Optional[int] = None) -> int:
        return self.emit(Opcode.JUMP_IF_TRUE, target_idx, lineno)

    def emit_jump_if_false(self, target_idx: int, lineno: Optional[int] = None) -> int:
        return self.emit(Opcode.JUMP_IF_FALSE, target_idx, lineno)

    def emit_call(self, argc: int, kwargc: int = 0, lineno: Optional[int] = None) -> int:
        arg = ((argc & 0xFFFF) << 16) | (kwargc & 0xFFFF)
        return self.emit(Opcode.CALL, arg, lineno)

    def emit_return(self, lineno: Optional[int] = None) -> int:
        return self.emit(Opcode.RETURN, 0, lineno)

    # --- Дисасемблер ---
    def dis(self) -> str:
        out = []
        out.append(f";; CodeObject name={self.name!r} file={self.filename!r} flags=0x{self.flags:08X}")
        out.append(f";; consts={len(self.consts)} names={len(self.names)} varnames={len(self.varnames)}")
        exc_map = {h: (s, e) for (s, e, h) in self.exc_table}
        for idx, ins in enumerate(self.bytecode):
            mark = "  "
            for (s, e, h) in self.exc_table:
                if idx == h:
                    mark = ">>"  # начало на exception handler
                    break
            line = f"{idx:04d}: {mark} {ins.op.name:<14} {ins.arg:10d}    ; ln={ins.lineno}"
            if ins.op in (Opcode.LOAD_CONST,):
                if ins.arg < len(self.consts):
                    line += f"   const={self.consts[ins.arg]!r}"
            if ins.op in (Opcode.LOAD_NAME, Opcode.STORE_NAME, Opcode.LOAD_GLOBAL, Opcode.STORE_GLOBAL, Opcode.LOAD_ATTR, Opcode.STORE_ATTR):
                if ins.arg < len(self.names):
                    line += f"   name={self.names[ins.arg]!r}"
            if ins.op in (Opcode.LOAD_FAST, Opcode.STORE_FAST):
                if ins.arg < len(self.varnames):
                    line += f"   var={self.varnames[ins.arg]!r}"
            out.append(line)
        # Exception table
        if self.exc_table:
            out.append(";; Exception table:")
            for (s, e, h) in self.exc_table:
                out.append(f";;   try [{s},{e}) -> handler {h}")
        return "\n".join(out)

    # --- Верификатор на стек-ефект (минимален) ---
    def verify_stack(self) -> None:
        """
        Проверява, че няма под- или над-изчерпване на стека по време на изпълнение,
        като прави прост анализ по контролния граф (без сложни данни).
        """
        n = len(self.bytecode)
        if n == 0:
            return

        # Инициален стек размер при вход: 0
        in_stack = [-1] * n
        in_stack[0] = 0

        changed = True
        while changed:
            changed = False
            for i, ins in enumerate(self.bytecode):
                cur = in_stack[i]
                if cur < 0:
                    continue
                pops, pushes = ins.stack_effect()
                if cur < pops:
                    raise ValueError(f"Stack underflow at {i}: need {pops}, have {cur}")
                out = cur - pops + pushes
                # Следващите PC
                successors = self._successors(i, ins)
                for s in successors:
                    if s < 0 or s >= n:
                        raise ValueError(f"Invalid jump target {s} at {i}")
                    if in_stack[s] == -1 or in_stack[s] != out:
                        # Позволяваме фиксиран стек размер на вход в basic block.
                        in_stack[s] = out
                        changed = True

    def _successors(self, idx: int, ins: Instruction) -> List[int]:
        n = len(self.bytecode)
        if ins.op == Opcode.JUMP:
            return [ins.arg]
        elif ins.op in (Opcode.JUMP_IF_TRUE, Opcode.JUMP_IF_FALSE):
            # условен скок: fallthrough и таргет
            nxt = idx + 1 if (idx + 1) < n else (n - 1)
            return [nxt, ins.arg]
        elif ins.op == Opcode.RETURN:
            return []
        else:
            nxt = idx + 1
            return [nxt] if nxt < n else []

    # =========================
    # Сериализация / Десериализация
    # =========================

    def to_bytes(self) -> bytes:
        """
        Формат:
        MAGIC(4) | ver(u16) | flags(u32)
        name(str) | filename(str)
        consts(u32){ tagged-const } | names(u32){ str } | varnames(u32){ str }
        exc_table(u32){ start(u32), end(u32), handler(u32) }
        code(u32){ (op(u16), arg(u32), lineno(u32)) * N }
        Стринговете са: len(u32) + utf8 байтове.
        Константите: тип(u8) + payload:
            0=None,1=Bool,2=Int,3=Float,4=Str,5=CodeObjectRef(index),6=Bytes(резерв)
        CodeObject се пази като отделен запис в consts: тип=5, payload=индекс към секция subcodes.
        За простота тук вграждаме вложени CodeObject директно като тип=5, последван от вложен сериализиран обект.
        """
        buf = io.BytesIO()
        w = buf.write

        def w_u16(x: int): w(struct.pack("<H", x))
        def w_u32(x: int): w(struct.pack("<I", x))

        def w_str(s: str):
            b = s.encode("utf-8")
            w_u32(len(b)); w(b)

        def w_const(c: Any):
            if c is None:
                w(b"\x00")
            elif isinstance(c, bool):
                w(b"\x01"); w(b"\x01" if c else b"\x00")
            elif isinstance(c, int):
                w(b"\x02"); w(struct.pack("<q", c))  # 64-bit int
            elif isinstance(c, float):
                w(b"\x03"); w(struct.pack("<d", c))
            elif isinstance(c, str):
                w(b"\x04"); w_str(c)
            elif isinstance(c, CodeObject):
                w(b"\x05")
                sub = c.to_bytes()
                w_u32(len(sub)); w(sub)
            else:
                raise TypeError(f"Unsupported const type: {type(c).__name__}")

        # header
        w(MAGIC)
        w_u16(FORMAT_VERSION)
        w_u32(self.flags)
        w_str(self.name)
        w_str(self.filename)

        # consts
        w_u32(len(self.consts))
        for c in self.consts:
            w_const(c)

        # names
        w_u32(len(self.names))
        for s in self.names:
            w_str(s)

        # varnames
        w_u32(len(self.varnames))
        for s in self.varnames:
            w_str(s)

        # exception table
        w_u32(len(self.exc_table))
        for (s, e, h) in self.exc_table:
            w_u32(s); w_u32(e); w_u32(h)

        # bytecode
        w_u32(len(self.bytecode))
        for ins in self.bytecode:
            w_u16(ins.op.value)
            w_u32(ins.arg)
            w_u32(ins.lineno)

        return buf.getvalue()

    @staticmethod
    def from_bytes(data: bytes) -> "CodeObject":
        r = io.BytesIO(data)

        def rd(n: int) -> bytes:
            b = r.read(n)
            if len(b) != n:
                raise EOFError("Unexpected EOF while reading bytecode")
            return b

        def r_u16() -> int:
            return struct.unpack("<H", rd(2))[0]

        def r_u32() -> int:
            return struct.unpack("<I", rd(4))[0]

        def r_str() -> str:
            ln = r_u32()
            return rd(ln).decode("utf-8")

        def r_const() -> Any:
            tag = rd(1)[0]
            if tag == 0:
                return None
            elif tag == 1:
                b = rd(1)[0]
                return bool(b)
            elif tag == 2:
                (v,) = struct.unpack("<q", rd(8))
                return int(v)
            elif tag == 3:
                (v,) = struct.unpack("<d", rd(8))
                return float(v)
            elif tag == 4:
                return r_str()
            elif tag == 5:
                ln = r_u32()
                sub = rd(ln)
                return CodeObject.from_bytes(sub)
            else:
                raise ValueError(f"Unknown const tag {tag}")

        # header
        magic = rd(4)
        if magic != MAGIC:
            raise ValueError("Invalid Zhar bytecode magic")
        ver = r_u16()
        if ver != FORMAT_VERSION:
            raise ValueError(f"Incompatible bytecode version {ver} != {FORMAT_VERSION}")
        flags = r_u32()
        name = r_str()
        filename = r_str()

        co = CodeObject(name=name, filename=filename, flags=flags)

        # consts
        nconst = r_u32()
        for _ in range(nconst):
            co.consts.append(r_const())

        # names
        nnames = r_u32()
        for _ in range(nnames):
            co.names.append(r_str())

        # varnames
        nvars = r_u32()
        for _ in range(nvars):
            co.varnames.append(r_str())

        # exception table
        nex = r_u32()
        for _ in range(nex):
            s = r_u32(); e = r_u32(); h = r_u32()
            co.exc_table.append((s, e, h))

        # bytecode
        nins = r_u32()
        # Обратно мапване value->Opcode:
        value_to_op = {op.value: op for op in Opcode}
        for _ in range(nins):
            opv = r_u16()
            op = value_to_op.get(opv)
            if op is None:
                raise ValueError(f"Unknown opcode value {opv}")
            arg = r_u32()
            ln = r_u32()
            co.bytecode.append(Instruction(op, arg, ln))

        return co


# =========================
# Помощни функции за компилатора
# =========================

COMPARE_CODES = {
    "LT": 0, "LE": 1, "GT": 2, "GE": 3, "EQ": 4, "NE": 5,
    "IN": 6, "NOT_IN": 7, "IS": 8, "IS_NOT": 9,
}

def encode_compare(name: str) -> int:
    try:
        return COMPARE_CODES[name]
    except KeyError:
        raise KeyError(f"Непознат код за сравнение: {name!r}")


# =========================
# Пример: малка програма
# =========================

def _demo() -> None:
    """
    Примерен байткод за: let a = 40 + 2; print(a); return a
    Само за локален тест: `python bytecode.py`
    """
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
    print(co.dis())

    blob = co.to_bytes()
    co2 = CodeObject.from_bytes(blob)
    print("----- round-trip -----")
    print(co2.dis())


if __name__ == "__main__":
    _demo()
