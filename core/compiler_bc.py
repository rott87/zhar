from typing import Any, List, Optional, Tuple

from .bytecode import Code, Instruction

# Очаква tuple-AST:
# NUM, STR, VAR_REF, UNARY, BIN_OP, CMP, NOT, AND, OR, CALL
# VAR, VAR_ANN, ASSIGN, PRINT, IF, WHILE, BLOCK, FUNC_DEF, RETURN, IMPORT


class Emitter:
    def __init__(self, name="<module>"):
        self.consts: List[Any] = []
        self.names: List[str] = []
        self.code: List[Instruction] = []
        self.name = name
        self.argnames: Optional[List[str]] = None

    def add_const(self, val) -> int:
        try:
            i = self.consts.index(val)
        except ValueError:
            self.consts.append(val)
            i = len(self.consts) - 1
        return i

    def add_name(self, name) -> int:
        try:
            i = self.names.index(name)
        except ValueError:
            self.names.append(name)
            i = len(self.names) - 1
        return i

    def emit(self, op, arg=None):
        self.code.append(Instruction(op, arg))
        return len(self.code) - 1

    def patch(self, pos, arg):
        self.code[pos].arg = arg


def compile_program(prog: List[Tuple]) -> Code:
    em = Emitter("<module>")
    for st in prog:
        emit_stmt(em, st)
    em.emit("RETURN")
    return Code(em.consts, em.names, em.code, name="<module>")


def emit_block(
    em: Emitter, block, loop_start=None, loop_end=None, break_positions=None
):
    assert block[0] == "BLOCK"
    if break_positions is None:
        break_positions = []
    for st in block[1]:
        emit_stmt(
            em,
            st,
            loop_start=loop_start,
            loop_end=loop_end,
            break_positions=break_positions,
        )


def emit_stmt(em: Emitter, s, loop_start=None, loop_end=None, break_positions=None):
    tag = s[0]
    if tag == "PRINT":
        emit_expr(em, s[1])
        em.emit("PRINT")
        return
    # Не дублираме печат за изрази от вида Печат(...)/Print(...)/покажи(...)
    if tag == "CALL":
        # Проверяваме дали func_expr е VAR_REF с име Печат/Print/покажи
        func_expr = s[1]
        if (
            isinstance(func_expr, tuple)
            and func_expr[0] == "VAR_REF"
            and func_expr[1] in ("Печат", "Print", "Печати", "покажи")
        ):
            emit_expr(em, s)
            em.emit("POP_TOP")  # Премахваме None резултата от стека
            return
    if tag == "VAR":
        name, expr = s[1], s[2]
        emit_expr(em, expr)
        em.emit("STORE_NAME", em.add_name(name))
        return
    if tag == "VAR_ANN":
        name, ann, expr = s[1], s[2], s[3]
        if expr is not None:
            emit_expr(em, expr)
            em.emit("STORE_NAME", em.add_name(name))
        return
    if tag == "ASSIGN":
        name, expr = s[1], s[2]
        emit_expr(em, expr)
        em.emit("STORE_NAME", em.add_name(name))
        return
    if tag == "IF":
        cond, then_blk, else_blk = s[1], s[2], s[3]
        emit_expr(em, cond)
        jfalse = em.emit("JUMP_IF_FALSE", None)
        emit_block(
            em,
            then_blk,
            loop_start=loop_start,
            loop_end=loop_end,
            break_positions=break_positions,
        )
        jend = em.emit("JUMP", None)
        em.patch(jfalse, len(em.code))
        if else_blk:
            emit_block(
                em,
                else_blk,
                loop_start=loop_start,
                loop_end=loop_end,
                break_positions=break_positions,
            )
        em.patch(jend, len(em.code))
        return
    if tag == "WHILE":
        # Запазваме позициите на BREAK инструкциите за патчване
        break_positions = []
        current_loop_start = len(em.code)
        emit_expr(em, s[1])
        jexit = em.emit("JUMP_IF_FALSE", None)
        # Компилираме тялото на цикъла с loop_start и loop_end=None (ще се патчне)
        # Събираме позициите на BREAK инструкциите
        emit_block(
            em,
            s[2],
            loop_start=current_loop_start,
            loop_end=None,
            break_positions=break_positions,
        )
        em.emit("JUMP", current_loop_start)
        current_loop_end = len(em.code)  # Адрес след цикъла
        em.patch(jexit, current_loop_end)
        # Патчваме всички BREAK инструкции да скачат до loop_end
        for break_pos in break_positions:
            em.patch(break_pos, current_loop_end)
        return
    if tag == "FOR":
        var, iterable, body = s[1], s[2], s[3]
        # Запазваме позициите на BREAK инструкциите за патчване
        for_break_positions: list[int] = []
        emit_expr(em, iterable)  # Стекът: iterable
        em.emit("GET_ITER")  # Стекът: iterator
        for_loop_start = len(em.code)
        em.emit(
            "FOR_ITER", None
        )  # Стекът: iterator, next_item (или iterator се премахва при jump)
        jdone = len(em.code) - 1  # Индексът на FOR_ITER инструкцията за patching
        # След FOR_ITER: iterator, next_item на стека
        em.emit(
            "STORE_NAME", em.add_name(var)
        )  # Стекът: iterator (запаметява next_item)
        emit_block(
            em,
            body,
            loop_start=for_loop_start,
            loop_end=None,
            break_positions=for_break_positions,
        )  # Стекът: iterator
        em.emit("JUMP", for_loop_start)
        for_loop_end = len(em.code)  # Адрес след цикъла
        # Патчваме всички BREAK инструкции да скачат до loop_end
        for break_pos in for_break_positions:
            em.patch(break_pos, for_loop_end)
        # Адресът където FOR_ITER да скочи при край
        em.patch(jdone, for_loop_end)
        return
    if tag == "FUNC_DEF":
        name, params, body = s[1], s[2], s[3]
        argnames = [p[0] if isinstance(p, tuple) else p for p in params]
        fem = Emitter(name)
        fem.argnames = argnames
        # Функциите нямат цикли, така че loop_start и loop_end са None
        emit_block(fem, body, loop_start=None, loop_end=None, break_positions=None)
        fem.emit("RETURN")
        fcode = Code(fem.consts, fem.names, fem.code, argnames=argnames, name=name)
        cidx = em.add_const(fcode)
        em.emit("MAKE_FUNCTION", cidx)
        em.emit("STORE_NAME", em.add_name(name))
        return
    if tag == "RETURN":
        emit_expr(em, s[1])
        em.emit("RETURN")
        return
    if tag == "BLOCK":
        emit_block(
            em,
            s,
            loop_start=loop_start,
            loop_end=loop_end,
            break_positions=break_positions,
        )
        return
    if tag == "CONTINUE":
        # Continue statement: скача до началото на цикъла
        if loop_start is not None:
            em.emit("JUMP", loop_start)
        else:
            # CONTINUE извън цикъл - VM ще хвърли грешка
            em.emit("CONTINUE")
        return
    if tag == "BREAK":
        # Break statement: скача до края на цикъла
        if loop_end is not None:
            em.emit("JUMP", loop_end)
        elif break_positions is not None:
            # Запазваме позицията за патчване след компилиране на цикъла
            break_pos = em.emit("JUMP", None)  # Плейсхолдер
            break_positions.append(break_pos)
        else:
            # BREAK извън цикъл - VM ще хвърли грешка
            em.emit("BREAK")
        return
    if tag == "IMPORT":
        # Import statement: импортирай "module" [като alias]
        module_name, alias = s[1], s[2]
        # Load импортирай function
        em.emit("LOAD_NAME", em.add_name("импортирай"))
        # Load module name as string constant
        em.emit("LOAD_CONST", em.add_const(module_name))
        # Call импортирай(module_name) - връща module dict на стека
        em.emit("CALL", 1)
        # Determine the name to store the module
        if alias:
            store_name = alias
        else:
            # Extract module base name from module_name (handle paths)
            module_base = module_name.split("/")[-1].split(".")[0]
            store_name = module_base
        # Store the module dict in locals/globals
        # STORE_NAME pops the value from stack and stores it
        em.emit("STORE_NAME", em.add_name(store_name))
        return
    if tag == "INDEX_ASSIGN":
        # Indexed assignment: obj[index] = value
        obj, index, value = s[1], s[2], s[3]
        emit_expr(em, obj)  # obj на стека
        emit_expr(em, index)  # obj, index на стека
        emit_expr(em, value)  # obj, index, value на стека
        em.emit("STORE_SUBSCR")  # Присвоява value към obj[index]
        return
    if tag == "ATTR_ASSIGN":
        # Attribute assignment: obj.attr = value
        obj, attr, value = s[1], s[2], s[3]
        emit_expr(em, obj)  # obj на стека
        emit_expr(em, value)  # obj, value на стека
        em.emit("STORE_ATTR", em.add_name(attr))  # Присвоява value към obj.attr
        return
    emit_expr(em, s)
    em.emit("PRINT")


def emit_expr(em: Emitter, e):
    tag = e[0]
    if tag == "NUM":
        em.emit("LOAD_CONST", em.add_const(e[1]))
        return
    if tag == "STR":
        em.emit("LOAD_CONST", em.add_const(e[1]))
        return
    if tag == "VAR_REF":
        name = e[1]
        low = str(name).lower()
        if low in ("истина", "true", "вярно", "истинно"):
            em.emit("LOAD_CONST", em.add_const(True))
            return
        if low in ("лъжа", "false", "невярно"):
            em.emit("LOAD_CONST", em.add_const(False))
            return
        if low == "pi":
            em.emit("LOAD_CONST", em.add_const(3.141592653589793))
            return
        if low == "e":
            em.emit("LOAD_CONST", em.add_const(2.718281828459045))
            return
        em.emit("LOAD_NAME", em.add_name(name))
        return
    if tag == "UNARY":
        op, x = e[1], e[2]
        emit_expr(em, x)
        if op == "-":
            em.emit("LOAD_CONST", em.add_const(-1))
            em.emit("BINARY_MUL")
        return
    if tag == "TERNARY":
        # Тернарен оператор: условие ? истина : лъжа
        condition, true_val, false_val = e[1], e[2], e[3]
        emit_expr(em, condition)
        emit_expr(em, true_val)
        emit_expr(em, false_val)
        em.emit("TERNARY")
        return
    if tag == "CALL":
        func_expr, args = e[1], e[2]
        # Компилираме func_expr като expression (може да е VAR_REF, ATTR, и т.н.)
        emit_expr(em, func_expr)
        # Компилираме args като expressions
        for a in args:
            emit_expr(em, a)
        em.emit("CALL", len(args))
        return
    if tag == "BIN_OP":
        op, a, b = e[1], e[2], e[3]
        emit_expr(em, a)
        emit_expr(em, b)
        if op in ("^", "**"):
            em.emit("BINARY_POW")
        elif op == "+":
            em.emit("BINARY_ADD")
        elif op == "-":
            em.emit("BINARY_SUB")
        elif op == "*":
            em.emit("BINARY_MUL")
        elif op == "/":
            em.emit("BINARY_DIV")
        elif op == "%":
            em.emit("BINARY_MOD")
        elif op == ">":
            em.emit("COMPARE_OP", ">")
        elif op == "<":
            em.emit("COMPARE_OP", "<")
        elif op == ">=":
            em.emit("COMPARE_OP", ">=")
        elif op == "<=":
            em.emit("COMPARE_OP", "<=")
        elif op == "==":
            em.emit("COMPARE_OP", "==")
        elif op == "!=":
            em.emit("COMPARE_OP", "!=")
        elif op == "=":
            # Assignment operator не се поддържа в expressions
            # Трябва да се използва Assign statement, не BIN_OP
            raise RuntimeError(
                f"Операторът '=' не може да се използва в израз. Използвайте Assign statement вместо това."
            )
        else:
            raise RuntimeError(f"Неподдържан оператор {op}")
        return
    if tag == "CMP":
        op, a, b = e[1], e[2], e[3]
        emit_expr(em, a)
        emit_expr(em, b)
        em.emit("COMPARE_OP", op)
        return
    if tag == "NOT":
        emit_expr(em, e[1])
        em.emit("UNARY_NOT")
        return
    if tag == "AND":
        emit_expr(em, e[1])
        jfalse = em.emit("JUMP_IF_FALSE", None)
        emit_expr(em, e[2])
        jend = em.emit("JUMP", None)
        em.patch(jfalse, len(em.code))
        em.emit("LOAD_CONST", em.add_const(False))
        em.patch(jend, len(em.code))
        return
    if tag == "OR":
        emit_expr(em, e[1])
        jfalse = em.emit("JUMP_IF_FALSE", None)
        em.emit("LOAD_CONST", em.add_const(True))
        jend = em.emit("JUMP", None)
        em.patch(jfalse, len(em.code))
        emit_expr(em, e[2])
        em.patch(jend, len(em.code))
        return
    if tag == "INDEX":
        obj, index = e[1], e[2]
        emit_expr(em, obj)
        emit_expr(em, index)
        em.emit("BINARY_SUBSCR")
        return
    if tag == "SLICE":
        obj, start, end, step = e[1], e[2], e[3], e[4]
        emit_expr(em, obj)
        # Опростяваме: слагаме стойностите директно (None означава липсва)
        if start is not None:
            emit_expr(em, start)
        else:
            em.emit("LOAD_CONST", em.add_const(None))
        if end is not None:
            emit_expr(em, end)
        else:
            em.emit("LOAD_CONST", em.add_const(None))
        if step is not None:
            emit_expr(em, step)
        else:
            em.emit("LOAD_CONST", em.add_const(None))
        em.emit("SLICE_SUBSCR")
        return
    if tag == "LIST":
        elements = e[1]
        for elem in elements:
            emit_expr(em, elem)
        em.emit("BUILD_LIST", len(elements))
        return
    if tag == "DICT":
        pairs = e[1]
        for key, value in pairs:
            emit_expr(em, key)
            emit_expr(em, value)
        em.emit("BUILD_DICT", len(pairs))
        return
    if tag == "ATTR":
        # AttributeAccess: obj.attr -> ("ATTR", obj, attr)
        obj, attr = e[1], e[2]
        emit_expr(em, obj)
        em.emit("LOAD_ATTR", em.add_name(attr))
        return
    raise RuntimeError(f"Неподдържан израз {tag}")
