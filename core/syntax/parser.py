from __future__ import annotations

from typing import List

from .ast import *
from .lexer import LexError, Tok, tokenize


class ParseError(SyntaxError):
    pass


class Parser:
    def __init__(self, src: str):
        self.src = src
        self.toks = list(tokenize(src))
        self.i = 0

    def cur(self) -> Tok:
        return self.toks[self.i]

    def peek(self, k=1) -> Tok:
        j = self.i + k
        return self.toks[j] if j < len(self.toks) else self.toks[-1]

    def accept(self, kind: str, val: str | None = None) -> bool:
        t = self.cur()
        if t.kind == kind and (val is None or t.value == val):
            self.i += 1
            return True
        return False

    def expect(self, kind: str, val: str | None = None) -> Tok:
        t = self.cur()
        # Поддръжка за OP токени с конкретна стойност
        if kind == "OP" and val is not None:
            if t.kind == kind and t.value == val:
                self.i += 1
                return t
        elif t.kind == kind and (val is None or t.value == val):
            self.i += 1
            return t
        exp = val if val is not None else kind
        src_line = self.src.split("\n")[t.line - 1]
        pointer = " " * (t.col - 1) + "^"
        raise ParseError(
            f"Синтактична грешка на ред {t.line}, колона {t.col}:\n"
            f"{src_line}\n{pointer}\n"
            f"Очаквах {exp}, получих {t.kind}('{t.value}')"
        )

    def parse(self) -> Program:
        body: List[Stmt] = []
        while self.cur().kind != "EOF":
            body.append(self.statement())
            # опционална точка и запетая или нов ред (вече е погълнат)
            if self.accept(";", None):
                pass
        if self.cur().kind != "EOF":
            t = self.cur()
            src_line = self.src.split("\n")[t.line - 1]
            pointer = " " * (t.col - 1) + "^"
            raise ParseError(
                f"Синтактична грешка на ред {t.line}, колона {t.col}:\n"
                f"{src_line}\n{pointer}\n"
                f"Лишен текст след края на израза"
            )
        # line/col = 1:1 за Program
        return Program(1, 1, body)

    def statement(self) -> Stmt:
        # IF условие: ако condition [тогава] { ... } [иначе { ... }] [край]
        if self.cur().kind == "IF":
            it = self.expect("IF")
            condition = self.expr_bp(0)
            then_body = []
            else_body = []

            # Опционален THEN или директно {
            if self.accept("THEN"):
                pass  # Просто преминаваме над THEN
            
            # Ако следва {, парсираме блок
            if self.cur().kind == "{":
                self.expect("{", None)
                while self.cur().kind != "}" and self.cur().kind != "EOF":
                    then_body.append(self.statement())
                    # Опционален ; след statement
                    if self.cur().kind == ";":
                        self.expect(";", None)
                self.expect("}", None)
            else:
                # Без скоби - парсираме до ELSE или END
                while self.cur().kind not in ("ELSE", "END", "}") and self.cur().kind != "EOF":
                    then_body.append(self.statement())
                    if self.accept(";", None):
                        pass

            # Проверяваме за else клауза
            if self.accept("ELSE"):
                # Ако следва {, парсираме блок
                if self.cur().kind == "{":
                    self.expect("{", None)
                    while self.cur().kind != "}" and self.cur().kind != "EOF":
                        else_body.append(self.statement())
                        # Опционален ; след statement
                        if self.cur().kind == ";":
                            self.expect(";", None)
                    self.expect("}", None)
                else:
                    # Без скоби - парсираме до END
                    while self.cur().kind != "END" and self.cur().kind != "EOF":
                        else_body.append(self.statement())
                        if self.accept(";", None):
                            pass

            # Опционален END (ако има)
            if self.cur().kind == "END":
                self.expect("END", None)
            
            return If(it.line, it.col, condition, then_body, else_body)

        # while цикъл
        if self.cur().kind == "IDENT" and self.cur().value == "while":
            wt = self.expect("IDENT")
            cond = self.expr_bp(0)
            body = []
            while self.cur().kind != "IDENT" or self.cur().value != "end":
                if self.cur().kind == "EOF":
                    raise ParseError("Незавършен while цикъл (липсва 'end')")
                body.append(self.statement())
                if self.accept(";", None):
                    pass
            self.expect("IDENT", "end")
            return While(wt.line, wt.col, cond, body)
        # for цикъл: за variable в iterable { body } или за variable в iterable ... end
        if self.cur().kind == "FOR":
            ft = self.expect("FOR")
            variable = self.expect("IDENT").value
            self.expect("IN")
            iterable = self.expr_bp(0)
            body = []
            
            # Ако следва {, парсираме блок
            if self.cur().kind == "{":
                self.expect("{", None)
                while self.cur().kind != "}" and self.cur().kind != "EOF":
                    body.append(self.statement())
                    # Опционален ; след statement
                    if self.cur().kind == ";":
                        self.expect(";", None)
                self.expect("}", None)
            else:
                # Без скоби - парсираме до END
                while self.cur().kind != "IDENT" or self.cur().value != "end":
                    if self.cur().kind == "EOF":
                        raise ParseError("Незавършен for цикъл (липсва 'end' или '}')")
                    body.append(self.statement())
                    if self.accept(";", None):
                        pass
                if self.cur().kind == "IDENT" and self.cur().value == "end":
                    self.expect("IDENT", "end")
            
            return For(ft.line, ft.col, variable, iterable, body)
        # LET присвояване: нека име [ : тип ] = expr
        if self.cur().kind == "LET":
            lt = self.expect("LET")
            # Името може да е IDENT, LIST, DICT или друг тип токен
            # Проверяваме дали следва ":" - ако да, значи текущият токен е име на променлива
            name_tok = self.cur()
            name = None
            
            # Проверяваме какво следва след текущия токен
            peek_idx = self.i + 1
            if peek_idx < len(self.toks):
                next_tok = self.toks[peek_idx]
                # Ако следва ":", значи текущият токен е име на променлива
                if next_tok.kind == ":":
                    # Текущият токен е име на променлива, може да е и тип токен
                    if name_tok.kind == "IDENT":
                        name = self.expect("IDENT").value
                    elif name_tok.kind in ("LIST", "DICT", "KW_LIST", "KW_DICT", "STRING", "KW_STRING"):
                        # Името съвпада с тип - използваме стойността на токена
                        name = name_tok.value
                        self.i += 1
                    else:
                        # Опитваме се да го третираме като идентификатор
                        name = name_tok.value
                        self.i += 1
                else:
                    # Не следва ":", значи е нормално име
                    if name_tok.kind == "IDENT":
                        name = self.expect("IDENT").value
                    else:
                        raise ParseError(f"Очаквах identifier, получих {name_tok.kind}('{name_tok.value}')")
            else:
                # Няма следващ токен - третираме като идентификатор
                if name_tok.kind == "IDENT":
                    name = self.expect("IDENT").value
                else:
                    raise ParseError(f"Очаквах identifier, получих {name_tok.kind}('{name_tok.value}')")
            
            # Проверяваме за опционална type annotation
            type_ann = None
            if self.cur().kind == ":":
                self.expect(":", None)
                type_ann = self.parse_type_annotation()
            
            self.expect("OP", "=")
            expr = self.expr_bp(0)
            return Assign(lt.line, lt.col, name, expr, type_annotation=type_ann)

        # SHOW команда: покажи expr
        if self.cur().kind == "SHOW":
            st = self.expect("SHOW")
            expr = self.expr_bp(0)
            return ExprStmt(st.line, st.col, Call(st.line, st.col, "покажи", [expr]))

        # IMPORT statement: импортирай "модул" [като псевдоним]
        if self.cur().kind == "IMPORT":
            it = self.expect("IMPORT")
            # Очакваме string literal за модул
            if self.cur().kind != "STRING":
                raise ParseError(
                    f"Очаквах string literal за модул при импортиране на ред {it.line}, колона {it.col}"
                )
            module_str = self.expect("STRING")
            # Премахваме кавичките
            module_name = module_str.value
            if len(module_name) >= 2 and module_name[0] == module_name[-1] and module_name[0] in ('"', "'"):
                module_name = module_name[1:-1]
            
            # Проверяваме за опционален псевдоним
            alias = None
            if self.cur().kind == "AS":
                self.expect("AS")
                if self.cur().kind != "IDENT":
                    raise ParseError(
                        f"Очаквах identifier за псевдоним след 'като' на ред {it.line}, колона {it.col}"
                    )
                alias_tok = self.expect("IDENT")
                alias = alias_tok.value
            
            # Създаваме Import statement като ExprStmt с Call към импортирай функцията
            # Това е временно решение - в бъдеще трябва да имаме ImportStmt в AST
            import_call = Call(it.line, it.col, "импортирай", [String(it.line, it.col, module_name)])
            return ExprStmt(it.line, it.col, import_call)

        # CLASS дефиниция: клас Име [наследи БазовКлас] { полета и методи }
        if self.cur().kind == "CLASS":
            return self.parse_class()
        
        # FUNCTION дефиниция: функция име([параметри]) [-> тип] { тело }
        if self.cur().kind == "FUNC":
            return self.parse_function()
        
        # RETURN statement: връщай [expr]
        if self.cur().kind == "RETURN":
            rt = self.expect("RETURN")
            value = None
            if self.cur().kind != "EOF" and self.cur().kind != "END":
                value = self.expr_bp(0)
            return Return(rt.line, rt.col, value)
        
        # присвояване: Име = expr
        if (
            self.cur().kind == "IDENT"
            and self.peek().kind == "OP"
            and self.peek().value == "="
        ):
            name = self.expect("IDENT").value
            eq = self.expect("OP", "=")
            expr = self.expr_bp(0)
            return Assign(eq.line, eq.col, name, expr)
        # иначе – израз
        e = self.expr_bp(0)
        return ExprStmt(e.line, e.col, e)

    # Pratt parser
    def lbp(self, tok: Tok) -> int:
        if tok.kind == "OP":
            return {
                "==": 10,
                "≡": 10,
                "!=": 10,
                "≠": 10,
                "<": 10,
                "по_малко_от": 10,
                ">": 10,
                "по_голямо_от": 10,
                "<=": 10,
                "≤": 10,
                "по_малко_или_равно_на": 10,
                ">=": 10,
                "≥": 10,
                "по_голямо_или_равно_на": 10,
                "+": 20,
                "плюс": 20,
                "-": 20,
                "минус": 20,
                "*": 30,
                "по": 30,
                "умножено_по": 30,
                "/": 30,
                "деление_на": 30,
                "разделено_на": 30,
                "%": 30,
            }.get(tok.value, 0)
        if tok.kind == "WORD_OP":
            # Word operators have same precedence as their symbolic equivalents
            return {
                "плюс": 20,
                "минус": 20,
                "по": 30,
                "умножено_по": 30,
                "деление_на": 30,
                "разделено_на": 30,
                "по_малко_от": 10,
                "по_голямо_от": 10,
                "по_малко_или_равно_на": 10,
                "по_голямо_или_равно_на": 10,
                "равно_на": 10,
                "различно_от": 10,
            }.get(tok.value, 0)
        if tok.kind == "(":
            return 40  # повикване
        if tok.kind == ".":
            return 45  # достъп до атрибут/метод
        return 0

    def expr_bp(self, min_bp: int) -> Expr:
        t = self.cur()
        # prefix / primary
        if t.kind == "NUMBER":
            self.i += 1
            node = Number(
                t.line,
                t.col,
                (
                    float(t.value)
                    if ("." in t.value or "e" in t.value or "E" in t.value)
                    else int(t.value)
                ),
            )
        elif t.kind == "STRING":
            self.i += 1
            node = String(t.line, t.col, t.value)
        elif t.kind == "TRUE":
            self.i += 1
            node = Name(
                t.line, t.col, "истина"
            )  # Третираме като име за булева стойност
        elif t.kind == "FALSE":
            self.i += 1
            node = Name(t.line, t.col, "лъжа")  # Третираме като име за булева стойност
        elif t.kind == "IDENT":
            self.i += 1
            # позволяваме директни повиквания на функции с Unicode име
            node = Name(t.line, t.col, t.value)
        elif t.kind == "PRINT":
            # PRINT (печат) може да се използва като функция в изрази
            self.i += 1
            node = Name(t.line, t.col, "печат")
        elif t.kind == "KW_SELF" or (t.kind.startswith("KW_") and t.value in ("себе_си", "нов", "наследи")):
            # Ключови думи като "себе_си", "нов", "наследи" могат да се използват като идентификатори в изрази
            self.i += 1
            node = Name(t.line, t.col, t.value)
        elif t.kind == "(":
            self.i += 1
            node = self.expr_bp(0)
            self.expect(")", None)
        elif t.kind == "[":
            node = self.list_lit()
        elif t.kind == "{":
            node = self.dict_lit()
        elif t.kind == "OP" and t.value == "-":
            # Префиксен минус
            self.i += 1
            operand = self.expr_bp(40)  # Висок приоритет за унарни оператори
            node = Call(t.line, t.col, "__unary__-", [operand])
        else:
            src_line = self.src.split("\n")[t.line - 1]
            pointer = " " * (t.col - 1) + "^"
            raise ParseError(
                f"Синтактична грешка на ред {t.line}, колона {t.col}:\n"
                f"{src_line}\n{pointer}\n"
                f"Неочакван токен {t.kind}('{t.value}')"
            )
        # инфикс/сufix loop
        while True:
            t = self.cur()
            # object literal: ClassName { field: value, ... }
            if t.kind == "{" and isinstance(node, Name):
                # Проверяваме дали следва { - това може да е object literal
                # За object literal, очакваме формат: идентификатор { поле: стойност, ... }
                from .ast import ObjectLiteral
                lcb = self.expect("{", None)
                fields: List[tuple[str, Expr]] = []
                if self.cur().kind != "}":
                    while True:
                        # Поле: идентификатор: стойност
                        if self.cur().kind == "IDENT":
                            field_name = self.expect("IDENT").value
                        else:
                            # Ако не е IDENT, опитваме се да вземем стойността на токена
                            field_name = self.cur().value
                            self.i += 1
                        self.expect(":", None)
                        field_value = self.expr_bp(0)
                        fields.append((field_name, field_value))
                        if not self.accept(",", None):
                            break
                self.expect("}", None)
                node = ObjectLiteral(lcb.line, lcb.col, class_name=node.id, fields=fields)
                continue
            # повикване: Име( args ) или obj.метод( args )
            if t.kind == "(" and (isinstance(node, Name) or isinstance(node, AttributeAccess)):
                lpar = self.expect("(", None)
                args: List[Expr] = []
                if self.cur().kind != ")":
                    while True:
                        args.append(self.expr_bp(0))
                        if not self.accept(",", None):
                            break
                self.expect(")", None)
                # За Name: използваме node.id
                # За AttributeAccess: конструираме низ като "obj.attr"
                if isinstance(node, Name):
                    func_name = node.id
                elif isinstance(node, AttributeAccess):
                    # Конструираме име на функция като "obj.attr"
                    if isinstance(node.obj, Name):
                        func_name = f"{node.obj.id}.{node.attr}"
                    else:
                        # За по-сложни случаи, използваме само attr
                        func_name = node.attr
                else:
                    func_name = str(node)
                node = Call(lpar.line, lpar.col, func_name, args)
                continue
            # индексация: obj[index] или obj[start:end:step]
            if t.kind == "[":
                lbr = self.expect("[", None)
                if self.accept(":", None):
                    # [:end] или [:end:step]
                    start = None
                    if self.cur().kind not in [":", "]"]:
                        end = self.expr_bp(0)
                    else:
                        end = None

                    step = None
                    if self.accept(":", None):
                        if self.cur().kind != "]":
                            step = self.expr_bp(0)

                    self.expect("]", None)
                    node = Slice(lbr.line, lbr.col, node, start, end, step)
                else:
                    # [index] или [start:end] или [start:end:step]
                    first = self.expr_bp(0)
                    if self.accept(":", None):
                        # Срез
                        start = first
                        if self.cur().kind not in [":", "]"]:
                            end = self.expr_bp(0)
                        else:
                            end = None

                        step = None
                        if self.accept(":", None):
                            if self.cur().kind != "]":
                                step = self.expr_bp(0)

                        self.expect("]", None)
                        node = Slice(lbr.line, lbr.col, node, start, end, step)
                    else:
                        # Индекс
                        self.expect("]", None)
                        node = Index(lbr.line, lbr.col, node, first)
                continue
            if t.kind == "DOT":
                lbp = self.lbp(t)
                if lbp < min_bp:
                    break
                self.i += 1
                # Атрибутът може да е IDENT или ключова дума (например "нов", "себе_си")
                if self.cur().kind == "IDENT":
                    attr = self.expect("IDENT", None)
                    attr_name = attr.value
                elif self.cur().kind == "KW_SELF":
                    attr = self.cur()
                    attr_name = "себе_си"
                    self.i += 1
                elif self.cur().kind.startswith("KW_") and self.cur().value in ("нов", "наследи"):
                    # Ключова дума като атрибут
                    attr = self.cur()
                    attr_name = attr.value
                    self.i += 1
                else:
                    # Опитваме се да вземем стойността на токена
                    attr = self.cur()
                    attr_name = attr.value
                    self.i += 1
                node = AttributeAccess(t.line, t.col, obj=node, attr=attr_name)
                continue
            if t.kind not in ("OP", "WORD_OP"):
                break
            lbp = self.lbp(t)
            if lbp < min_bp:
                break
            op = t.value
            self.i += 1
            rhs = self.expr_bp(lbp + 1)
            # за 1.0-1α не строим бинарни възли; ще изпълним „на място"
            # чрез Call към специални имена, за да поддържаме простота в executor-а
            node = Call(t.line, t.col, f"__binop__{op}", [node, rhs])
        return node

    def list_lit(self) -> ListExpr:
        lbr = self.expect("[", None)
        els: List[Expr] = []
        if self.cur().kind != "]":
            while True:
                els.append(self.expr_bp(0))
                if not self.accept(",", None):
                    break
        self.expect("]", None)
        return ListExpr(lbr.line, lbr.col, els)

    def dict_lit(self) -> DictExpr:
        lcb = self.expect("{", None)
        entries: List[tuple[Expr, Expr]] = []
        if self.cur().kind != "}":
            while True:
                key = self.expr_bp(0)
                self.expect(":", None)
                val = self.expr_bp(0)
                entries.append((key, val))
                if not self.accept(",", None):
                    break
        self.expect("}", None)
        return DictExpr(lcb.line, lcb.col, entries)

    def parse_type_annotation(self) -> TypeAnnotation:
        """Парсира type annotation: цяло, низ, списък<цяло>, речник<низ, цяло>"""
        from .ast import TypeAnnotation
        
        # Проверяваме дали е речник (има два типа аргумента)
        if self.cur().kind == "DICT" or self.cur().kind == "KW_DICT" or (self.cur().kind == "IDENT" and self.cur().value == "речник"):
            dict_tok = self.cur()
            self.i += 1  # Преминаваме над типа
            
            # Очакваме <key_type, value_type>
            if self.cur().kind == "OP" and self.cur().value == "<":
                self.expect("OP", "<")
                key_type = self.parse_type_annotation()
                self.expect(",", None)
                value_type = self.parse_type_annotation()
                self.expect("OP", ">")
                return TypeAnnotation(
                    dict_tok.line, dict_tok.col,
                    type_name="речник",
                    is_dict=True,
                    key_type=key_type,
                    value_type=value_type
                )
            else:
                # Речник без generic аргументи
                return TypeAnnotation(dict_tok.line, dict_tok.col, type_name="речник")
        
        # Проверяваме за списък<тип>
        if self.cur().kind == "LIST" or self.cur().kind == "KW_LIST" or (self.cur().kind == "IDENT" and self.cur().value == "списък"):
            list_tok = self.cur()
            self.i += 1  # Преминаваме над типа
            
            # Проверяваме за generic аргументи
            if self.cur().kind == "OP" and self.cur().value == "<":
                self.expect("OP", "<")
                inner_type = self.parse_type_annotation()
                self.expect("OP", ">")
                return TypeAnnotation(
                    list_tok.line, list_tok.col,
                    type_name="списък",
                    generic_args=[inner_type]
                )
            else:
                # Списък без generic аргументи
                return TypeAnnotation(list_tok.line, list_tok.col, type_name="списък")
        
        # Базови типове: цяло, реално, низ, булев
        # Мапване на токени към типове (включително STRING за "низ")
        type_names = {
            "KW_INT": "цяло",
            "KW_FLOAT": "реално",
            "KW_STRING": "низ",
            "STRING": "низ",  # Лексерът може да връща STRING за "низ" в някои случаи
            "KW_BOOL": "булев",
            "KW_SET": "множество",
            "KW_TUPLE": "кортеж",
        }
        
        # Проверяваме дали е ключова дума за тип
        if self.cur().kind in type_names:
            type_tok = self.cur()
            type_name = type_names[self.cur().kind]
            self.i += 1
            return TypeAnnotation(type_tok.line, type_tok.col, type_name=type_name)
        
        # Проверяваме дали е идентификатор с име на тип (fallback)
        # Специален случай: "низ" може да е STRING токен или IDENT
        if self.cur().kind == "IDENT" or (self.cur().kind == "STRING" and self.cur().value == "низ"):
            type_tok = self.cur()
            type_name = type_tok.value
            # Проверяваме дали е известен тип
            known_types = {"цяло", "реално", "низ", "булев", "списък", "речник", "множество", "кортеж"}
            if type_name in known_types:
                self.i += 1
                return TypeAnnotation(type_tok.line, type_tok.col, type_name=type_name)
            # Ако не е известен тип, но е IDENT, приемаме го като име на клас или друг тип
            # (това позволява използването на имена на класове като типове)
            if self.cur().kind == "IDENT":
                self.i += 1
                return TypeAnnotation(type_tok.line, type_tok.col, type_name=type_name)
        
        # Ако не е разпознат тип, хвърляме грешка
        t = self.cur()
        src_line = self.src.split("\n")[t.line - 1]
        pointer = " " * (t.col - 1) + "^"
        raise ParseError(
            f"Неразпознат тип на ред {t.line}, колона {t.col}:\n"
            f"{src_line}\n{pointer}\n"
            f"Очаквах тип (цяло, реално, низ, булев, списък<тип>, речник<тип, тип>, или име на клас), получих {t.kind}('{t.value}')"
        )

    def parse_parameter(self) -> Parameter:
        """Парсира параметър: име [: тип]"""
        from .ast import Parameter
        
        # Параметърът е идентификатор или ключова дума (например "себе_си")
        if self.cur().kind == "IDENT":
            param_tok = self.expect("IDENT")
            param_name = param_tok.value
        else:
            # Ако не е IDENT, опитваме се да вземем стойността на токена
            # (може да е ключова дума, която се използва като име на параметър)
            param_tok = self.cur()
            param_name = param_tok.value
            self.i += 1  # Преминаваме над токена
        
        # Проверяваме за опционална type annotation
        type_ann = None
        if self.cur().kind == ":":
            self.expect(":", None)
            type_ann = self.parse_type_annotation()
        
        return Parameter(param_tok.line, param_tok.col, param_name, type_ann)

    def parse_function(self) -> Function:
        """Парсира функция: функция име([параметри]) [-> тип] { тело }"""
        from .ast import Function, Parameter, Return
        
        func_tok = self.expect("FUNC")
        # Името на функцията може да е IDENT или ключова дума (например "нов")
        if self.cur().kind == "IDENT":
            func_name = self.expect("IDENT").value
        elif self.cur().kind in ("KW_NEW", "KW_SELF", "KW_INHERIT") or self.cur().value in ("нов", "себе_си", "наследи"):
            # Приемаме ключови думи като имена на функции
            func_name = self.cur().value
            self.i += 1  # Преминаваме над ключовата дума
        else:
            # Опитваме се да вземем стойността на токена, дори да е ключова дума
            func_name = self.cur().value
            self.i += 1
        
        # Параметри
        self.expect("(", None)
        params: List[Parameter] = []
        if self.cur().kind != ")":
            # Има поне един параметър
            params.append(self.parse_parameter())
            while self.cur().kind == ",":
                self.expect(",", None)
                params.append(self.parse_parameter())
        self.expect(")", None)
        
        # Проверяваме за return type annotation (-> тип)
        return_type = None
        if self.cur().kind == "OP" and self.cur().value == "->":
            self.expect("OP", "->")
            return_type = self.parse_type_annotation()
        
        # Тяло на функцията (може да започва с { или директно statements)
        body: List[Stmt] = []
        if self.cur().kind == "{":
            self.expect("{", None)
            while self.cur().kind != "}" and self.cur().kind != "EOF":
                body.append(self.statement())
                # Опционален ; след statement
                if self.cur().kind == ";":
                    self.expect(";", None)
            self.expect("}", None)
        else:
            # Тяло без скоби - парсираме до "край"
            while self.cur().kind != "END" and self.cur().kind != "EOF":
                body.append(self.statement())
                # Опционален ; след statement
                if self.cur().kind == ";":
                    self.expect(";", None)
            if self.cur().kind == "END":
                self.expect("END", None)
        
        return Function(func_tok.line, func_tok.col, func_name, params, body, return_type)

    def parse_class(self) -> Class:
        """Парсира клас: клас Име [наследи БазовКлас] { полета и методи }"""
        from .ast import Class, Field, Function
        
        class_tok = self.expect("CLASS")
        class_name = self.expect("IDENT").value
        
        # Проверяваме за наследяване
        base_class = None
        if self.cur().kind == "INHERIT":
            self.expect("INHERIT", None)
            base_class = self.expect("IDENT").value
        elif self.cur().kind == "IDENT" and self.cur().value == "наследи":
            # "наследи" като идентификатор (fallback)
            self.expect("IDENT", "наследи")
            base_class = self.expect("IDENT").value
        
        # Очакваме {
        self.expect("{", None)
        
        fields: List[Field] = []
        methods: List[Function] = []
        
        # Парсираме полета и методи до }
        while self.cur().kind != "}" and self.cur().kind != "EOF":
            # Проверяваме дали е поле (име: тип [= стойност];) или метод (функция ...)
            if self.cur().kind == "FUNC":
                # Метод
                method = self.parse_function()
                methods.append(method)
            else:
                # Поле: име: тип [= стойност];
                field_name = self.expect("IDENT").value
                field_type = None
                field_default = None
                
                # Проверяваме за type annotation
                if self.cur().kind == ":":
                    self.expect(":", None)
                    field_type = self.parse_type_annotation()
                
                # Проверяваме за default стойност
                if self.cur().kind == "OP" and self.cur().value == "=":
                    self.expect("OP", "=")
                    field_default = self.expr_bp(0)
                
                # Очакваме ; след поле
                if self.cur().kind == ";":
                    self.expect(";", None)
                
                fields.append(Field(class_tok.line, class_tok.col, field_name, field_type, field_default))
        
        self.expect("}", None)
        
        return Class(class_tok.line, class_tok.col, class_name, fields, methods, base_class)


def parse(src: str) -> Program:
    try:
        return Parser(src).parse()
    except (LexError, ParseError) as e:
        raise
