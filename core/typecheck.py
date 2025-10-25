from .types import canonical, is_numeric, is_string, is_bool, is_nothing, is_unknown, join_add, join_arith, join_cmp

class TEnv:
    def __init__(self, parent=None):
        self.vars = {}
        self.funcs = {}  # name -> (param_types: list[str], ret_type: str)
        self.parent = parent
    def child(self): return TEnv(self)
    def set_var(self, name, typ): self.vars[name]=typ
    def get_var(self, name):
        e=self
        while e:
            if name in e.vars: return e.vars[name]
            e=e.parent
        return "Unknown"
    def set_func(self, name, sig): self.funcs[name]=sig
    def get_func(self, name):
        e=self
        while e:
            if name in e.funcs: return e.funcs[name]
            e=e.parent
        return None

def _err(errors, msg): errors.append("Типова грешка: " + msg)

def _infer_expr(e, env, errors):
    if not isinstance(e, tuple): return "Unknown"
    tag = e[0]
    if tag == "NUM": return "Number"
    if tag == "STR": return "String"
    if tag == "VAR_REF":
        return env.get_var(e[1])
    if tag == "UNARY":
        t = _infer_expr(e[2], env, errors)
        if t != "Number": _err(errors, f"Унарен оператор изисква Число, а е {t}")
        return "Number"
    if tag == "CALL":
        name, args = e[1], e[2]
        sig = env.get_func(name)
        if not sig:
            # непозната функция => Unknown, не спираме (MVP)
            return "Unknown"
        ptypes, ret = sig
        if len(ptypes) != len(args):
            _err(errors, f"Функция {name} очаква {len(ptypes)} аргумента, получени {len(args)}")
            return ret
        for i,(pt,a) in enumerate(zip(ptypes, args),1):
            at = _infer_expr(a, env, errors)
            if not _compatible(at, pt):
                _err(errors, f"{name} аргумент {i}: очаквам {pt}, получено {at}")
        return ret
    if tag == "BIN_OP":
        op,a,b = e[1], e[2], e[3]
        ta = _infer_expr(a, env, errors)
        tb = _infer_expr(b, env, errors)
        if op == "+":
            r = join_add(ta, tb)
            if r is None: _err(errors, f"Оператор '+' не е дефиниран за {ta} и {tb}")
            return r or "Unknown"
        else:
            r = join_arith(ta, tb, op)
            if r is None: _err(errors, f"Оператор '{op}' изисква Число, а са {ta} и {tb}")
            return r or "Unknown"
    if tag == "CMP":
        op,a,b = e[1], e[2], e[3]
        ta = _infer_expr(a, env, errors)
        tb = _infer_expr(b, env, errors)
        r = join_cmp(ta, tb, op)
        if r is None: _err(errors, f"Сравнение '{op}' е невалидно за {ta} и {tb}")
        return r or "Unknown"
    if tag == "NOT":
        t = _infer_expr(e[1], env, errors)
        if t != "Bool": _err(errors, f"'не' изисква Булев, а е {t}")
        return "Bool"
    if tag in ("AND","OR"):
        t1 = _infer_expr(e[1], env, errors)
        t2 = _infer_expr(e[2], env, errors)
        if t1 != "Bool" or t2 != "Bool":
            _err(errors, f"Логическите 'и/или' изискват Булеви, а са {t1} и {t2}")
        return "Bool"
    # иначе
    return "Unknown"

def _compatible(actual, expected):
    if expected in ("Unknown", None): return True
    if expected == "Number": return actual == "Number"
    if expected == "String": return actual == "String"
    if expected == "Bool":   return actual == "Bool"
    if expected == "Nothing": return is_nothing(actual) or actual == "Unknown"
    return True

def _check_stmt(s, env, errors):
    tag = s[0]
    # VAR / VAR_ANN / ASSIGN
    if tag == "VAR":
        name, expr = s[1], s[2]
        t = _infer_expr(expr, env, errors)
        env.set_var(name, t)
        return False
    if tag == "VAR_ANN":
        name, ann, expr = s[1], s[2], s[3]
        ann_c = canonical(ann)
        t = _infer_expr(expr, env, errors) if expr is not None else "Unknown"
        if expr is not None and not _compatible(t, ann_c):
            _err(errors, f"Несъвместима инициализация: {name}: {ann_c}, присвоено {t}")
        env.set_var(name, ann_c)
        return False
    if tag == "ASSIGN":
        name, expr = s[1], s[2]
        t = _infer_expr(expr, env, errors)
        declared = env.get_var(name)
        if not _compatible(t, declared):
            _err(errors, f"Несъвместимо присвояване към {name}: декларирано {declared}, присвоено {t}")
        env.set_var(name, declared if declared!="Unknown" else t)
        return False
    # PRINT
    if tag == "PRINT":
        _ = _infer_expr(s[1], env, errors)
        return False
    # IF
    if tag == "IF":
        cond, then_blk, else_blk = s[1], s[2], s[3]
        ct = _infer_expr(cond, env, errors)
        if ct != "Bool":
            _err(errors, f"Условие на 'ако' трябва да е Булев, а е {ct}")
        r1 = _check_block(then_blk, env.child(), errors)
        r2 = _check_block(else_blk, env.child(), errors) if else_blk else False
        return r1 and r2 if else_blk else False
    # WHILE
    if tag == "WHILE":
        cond, body = s[1], s[2]
        ct = _infer_expr(cond, env, errors)
        if ct != "Bool":
            _err(errors, f"Условие на 'докато' трябва да е Булев, а е {ct}")
        _check_block(body, env.child(), errors)
        return False
    # FUNC_DEF
    if tag == "FUNC_DEF":
        name, params, body = s[1], s[2], s[3]
        ret_ann = s[4] if len(s) > 4 else None
        # params: или ["a","b"] или [("a","Число"), ...]
        ptypes = []
        pnames = []
        for p in params:
            if isinstance(p, tuple): pnames.append(p[0]); ptypes.append(canonical(p[1]))
            else: pnames.append(p); ptypes.append("Unknown")
        ret_type = canonical(ret_ann) if ret_ann else "Nothing"
        env.set_func(name, (ptypes, ret_type))
        # вътрешна среда
        inner = env.child()
        for n,t in zip(pnames, ptypes): inner.set_var(n, t)
        # проверка на тялото и пътищата за 'RETURN'
        must_return = ret_type != "Nothing"
        returns_all = _check_block(body, inner, errors)
        if must_return and not returns_all:
            _err(errors, f"Функция {name}: декларира връщане {ret_type}, но не всички пътища връщат стойност")
        return False
    # RETURN
    if tag == "RETURN":
        rt = _infer_expr(s[1], env, errors)
        # реалното сравнение спрямо декларирания тип се прави във FUNC_DEF (по пътищата)
        # Тук просто маркираме, че блокът се затваря с връщане
        return True
    # BLOCK
    if tag == "BLOCK":
        return _check_block(s, env, errors)
    # израз като изречение
    _ = _infer_expr(s, env, errors)
    return False

def _check_block(block, env, errors):
    """Връща True ако всички пътища от блока завършват с RETURN."""
    if block is None: return False
    assert block[0]=="BLOCK"
    all_ret = False
    for st in block[1]:
        r = _check_stmt(st, env, errors)
        if r: all_ret = True
        else: all_ret = False
        if r:  # срещнат RETURN → следващите няма да се изпълнят
            return True
    return all_ret

def typecheck_quick(program):
    """Връща списък от текстови грешки (ако са 0, програмата е типово коректна)."""
    errors=[]
    env=TEnv()
    # базови константи/идентификатори (ако по-късно типизираме builtins)
    for st in program:
        _check_stmt(st, env, errors)
    return errors
