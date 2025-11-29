from __future__ import annotations

from typing import List, Optional

from .ast import *
from .lexer import LexError, Tok, tokenize
from .ast import Name, AttributeAccess, String, Call, ExprStmt
from .error_handler import ErrorHandler, ParseErrorCode, Span


class ParseError(SyntaxError):
    """Backward compatibility - старият ParseError."""

    pass


class Parser:
    def __init__(self, src: str, use_error_handler: bool = True):
        """Инициализира парсер.

        Args:
            src: Изходният код
            use_error_handler: Използвай новия error handler (по подразбиране True)
        """
        self.src = src
        self.toks = list(tokenize(src))
        self.i = 0
        self.use_error_handler = use_error_handler
        self.error_handler: Optional[ErrorHandler] = None

        if use_error_handler:
            self.error_handler = ErrorHandler(src)

    def cur(self) -> Tok:
        return self.toks[self.i]  # type: ignore[no-any-return]

    def peek(self, k: int = 1) -> Tok:
        j = self.i + k
        return self.toks[j] if j < len(self.toks) else self.toks[-1]  # type: ignore[no-any-return]

    def accept(self, kind: str, val: str | None = None) -> bool:
        t = self.cur()
        if t.kind == kind and (val is None or t.value == val):
            self.i += 1
            return True
        return False

    def expect(self, kind: str, val: str | None = None) -> Tok:
        """Очаква токен от определен вид.

        Args:
            kind: Вид на токена
            val: Стойност на токена (опционално)

        Returns:
            Токенът

        Raises:
            ParseError: Ако токенът не е очакваният
        """
        t = self.cur()
        # Поддръжка за OP токени с конкретна стойност
        if kind == "OP" and val is not None:
            if t.kind == kind and t.value == val:
                self.i += 1
                return t
        elif t.kind == kind and (val is None or t.value == val):
            self.i += 1
            return t

        # Грешка - използваме error handler ако е наличен
        exp = val if val is not None else kind
        received = f"{t.kind}('{t.value}')" if hasattr(t, 'value') else str(t.kind)

        if self.error_handler:
            span = Span.from_token(t)
            self.error_handler.unexpected_token(
                t, expected=exp, suggestion=self._suggest_fix(kind, val, t)
            )
            # Връщаме токена за error recovery
            return t
        else:
            # Старо поведение - хвърляме exception
            src_line = self.src.split("\n")[t.line - 1]
            pointer = " " * (t.col - 1) + "^"
            raise ParseError(
                f"Синтактична грешка на ред {t.line}, колона {t.col}:\n"
                f"{src_line}\n{pointer}\n"
                f"Очаквах {exp}, получих {received}"
            )

    def _suggest_fix(
        self, expected_kind: str, expected_val: str | None, token: Tok
    ) -> str | None:
        """Предлага поправка за грешка.

        Args:
            expected_kind: Очакван вид
            expected_val: Очаквана стойност
            token: Текущият токен

        Returns:
            Предложение за поправка или None
        """
        # Прости suggestions
        if expected_kind == "}" and token.kind != "}":
            return "Добавете затваряща скоба '}'"
        if expected_kind == ")" and token.kind != ")":
            return "Добавете затваряща скоба ')'"
        if expected_kind == "]" and token.kind != "]":
            return "Добавете затваряща скоба ']'"
        if expected_kind == "IDENT" and token.kind != "IDENT":
            return "Очаква се идентификатор"
        if expected_kind == "STRING" and token.kind != "STRING":
            return "Очаква се низ в кавички"
        return None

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
                    # Проверяваме дали не е }, за да не опитваме да парсираме } като statement
                    if self.cur().kind == "}":
                        break
                    try:
                        stmt = self.statement()
                        then_body.append(stmt)
                    except ParseError:
                        # Ако получим ParseError (напр. за }), спираме парсирането
                        if self.cur().kind == "}":
                            break
                        raise
                    # Опционален ; след statement
                    if self.cur().kind == ";":
                        self.expect(";", None)
                self.expect("}", None)
            else:
                # Без скоби - парсираме до ELSE или END
                while (
                    self.cur().kind not in ("ELSE", "END", "}")
                    and self.cur().kind != "EOF"
                ):
                    then_body.append(self.statement())
                    if self.accept(";", None):
                        pass

            # Проверяваме за else клауза
            if self.accept("ELSE"):
                # Проверяваме за "иначе ако" (else if) конструкция
                # Ако след ELSE има IF, парсираме като else if (вложен If в else клауза)
                if self.cur().kind == "IF" or (
                    self.cur().kind == "IDENT" and self.cur().value == "ако"
                ):
                    # Парсираме вложен If statement като else if
                    else_if_stmt = self.statement()
                    # Създаваме блок с един statement (вложения If)
                    else_body = [else_if_stmt]
                # Ако следва {, парсираме блок
                elif self.cur().kind == "{":
                    self.expect("{", None)
                    while self.cur().kind != "}" and self.cur().kind != "EOF":
                        # Проверяваме дали не е }, за да не опитваме да парсираме } като statement
                        if self.cur().kind == "}":
                            break
                        try:
                            stmt = self.statement()
                            else_body.append(stmt)
                        except ParseError:
                            # Ако получим ParseError (напр. за }), спираме парсирането
                            if self.cur().kind == "}":
                                break
                            raise
                        # Опционален ; след statement
                        if self.cur().kind == ";":
                            self.expect(";", None)
                    self.expect("}", None)
                else:
                    # Без скоби - парсираме до END
                    while self.cur().kind != "END" and self.cur().kind != "EOF":
                        # Проверяваме дали не е END, за да не опитваме да парсираме END като statement
                        if self.cur().kind == "END":
                            break
                        try:
                            stmt = self.statement()
                            else_body.append(stmt)
                        except ParseError:
                            # Ако получим ParseError (напр. за END), спираме парсирането
                            if self.cur().kind == "END":
                                break
                            raise
                        if self.accept(";", None):
                            pass

            # Опционален END (ако има)
            if self.cur().kind == "END":
                self.expect("END", None)

            return If(it.line, it.col, condition, then_body, else_body)

        # наблюдавай блок
        if self.cur().kind == "IDENT" and self.cur().value == "наблюдавай":
            return self._parse_observe_block()

        # while/докато цикъл
        if self.cur().kind == "WHILE" or (
            self.cur().kind == "IDENT" and self.cur().value in ("while", "докато")
        ):
            if self.cur().kind == "WHILE":
                wt = self.expect("WHILE")
            else:
                wt = self.expect("IDENT")
            cond = self.expr_bp(0)
            body = []

            # Ако следва {, парсираме блок
            if self.cur().kind == "{":
                self.expect("{", None)
                while self.cur().kind != "}" and self.cur().kind != "EOF":
                    # Проверяваме дали не е }, за да не опитваме да парсираме } като statement
                    if self.cur().kind == "}":
                        break
                    try:
                        stmt = self.statement()
                        body.append(stmt)
                    except ParseError:
                        # Ако получим ParseError (напр. за }), спираме парсирането
                        if self.cur().kind == "}":
                            break
                        raise
                    # Опционален ; след statement
                    if self.cur().kind == ";":
                        self.expect(";", None)
                self.expect("}", None)
            else:
                # Без скоби - парсираме до END или "край"
                while (
                    self.cur().kind != "END"
                    and self.cur().kind != "EOF"
                    and not (
                        self.cur().kind == "IDENT"
                        and self.cur().value in ("end", "край")
                    )
                ):
                    body.append(self.statement())
                    if self.accept(";", None):
                        pass
                # Пропускаме END или "край"
                if self.cur().kind == "END":
                    self.expect("END", None)
                elif self.cur().kind == "IDENT" and self.cur().value in ("end", "край"):
                    self.expect("IDENT", None)
            return While(wt.line, wt.col, cond, body)
        # for цикъл: за variable в iterable { body } или за variable в iterable ... end
        # ИЛИ C-style: за i = 0; i <= N; i = i + 1 { body }
        if self.cur().kind == "FOR":
            ft = self.expect("FOR")
            variable_tok = self.expect("IDENT")
            variable = variable_tok.value

            # Проверяваме дали е C-style for цикъл (за i = 0; i <= N; i = i + 1)
            # или Python-style for цикъл (за i в iterable)
            # След expect("IDENT"), cur() вече е токенът след IDENT
            is_c_style = False
            if self.cur().kind == "OP" and self.cur().value == "=":
                is_c_style = True

            if is_c_style:
                # C-style for цикъл: за i = init; condition; increment { body }
                # Парсираме инициализацията: i = 0 (assignment statement)
                # Вече сме прочели FOR и IDENT, сега cur() е OP('=')
                name = variable  # Вече сме прочели името
                self.expect("OP", "=")
                init_expr = self.expr_bp(0)  # Парсираме expression след =
                init_stmt = Assign(ft.line, ft.col, name, init_expr)
                self.expect(";", None)
                # Парсираме условието: i <= степен (може да е празно)
                condition: Expr | None = None  # type: ignore[no-redef]
                if self.cur().kind != ";":
                    condition = self.expr_bp(0)
                else:
                    # Празно условие - винаги true
                    from .ast import Number

                    condition = Number(ft.line, ft.col, True)
                self.expect(";", None)
                # Парсираме инкремента: i = i + 1 (може да е празно)
                increment: Stmt | None = None
                if self.cur().kind not in ("{", "EOF") and not (
                    self.cur().kind == "IDENT" and self.cur().value == "end"
                ):
                    # Проверяваме дали е assignment (i = i + 1)
                    if (
                        self.cur().kind == "IDENT"
                        and self.peek().kind == "OP"
                        and self.peek().value == "="
                    ):
                        # Assignment: i = i + 1
                        name = self.expect("IDENT").value
                        self.expect("OP", "=")
                        inc_expr = self.expr_bp(0)  # Парсираме expression след =
                        increment = Assign(ft.line, ft.col, name, inc_expr)
                    else:
                        # Не е assignment, парсираме като expression statement
                        inc_expr = self.expr_bp(0)
                        increment = ExprStmt(ft.line, ft.col, inc_expr)

                # Парсираме тялото
                body = []
                if self.cur().kind == "{":
                    self.expect("{", None)
                    while self.cur().kind != "}" and self.cur().kind != "EOF":
                        # Проверяваме дали не е }, за да не опитваме да парсираме } като statement
                        if self.cur().kind == "}":
                            break
                        try:
                            stmt = self.statement()
                            body.append(stmt)
                        except ParseError:
                            # Ако получим ParseError (напр. за }), спираме парсирането
                            if self.cur().kind == "}":
                                break
                            raise
                        # Опционален ; след statement
                        if self.cur().kind == ";":
                            self.expect(";", None)
                    self.expect("}", None)
                else:
                    # Без скоби - парсираме до END
                    while self.cur().kind != "IDENT" or self.cur().value != "end":
                        if self.cur().kind == "EOF":
                            raise ParseError(
                                "Незавършен for цикъл (липсва 'end' или '}')"
                            )
                        body.append(self.statement())
                        if self.accept(";", None):
                            pass
                    if self.cur().kind == "IDENT" and self.cur().value == "end":
                        self.expect("IDENT", "end")

                # За C-style for цикъл, конвертираме го в while цикъл с init, condition и increment
                # Създаваме блок с init, while цикъл с condition и body + increment
                from .ast import Block

                # Създаваме while цикъл с condition и body + increment
                body_with_increment = body[:]
                if increment:
                    body_with_increment.append(increment)
                while_loop = While(ft.line, ft.col, condition, body_with_increment)
                # Връщаме блок с init (ако има) и while цикъл
                block_body: list[Stmt] = []
                if init_stmt:
                    block_body.append(init_stmt)
                block_body.append(while_loop)
                return Block(ft.line, ft.col, block_body)
            else:
                # Python-style for цикъл: за variable в iterable { body }
                self.expect("IN")
                iterable = self.expr_bp(0)
                body = []

                # Ако следва {, парсираме блок
                if self.cur().kind == "{":
                    self.expect("{", None)
                    while self.cur().kind != "}" and self.cur().kind != "EOF":
                        # Проверяваме дали не е }, за да не опитваме да парсираме } като statement
                        if self.cur().kind == "}":
                            break
                        try:
                            stmt = self.statement()
                            body.append(stmt)
                        except ParseError:
                            # Ако получим ParseError (напр. за }), спираме парсирането
                            if self.cur().kind == "}":
                                break
                            raise
                        # Опционален ; след statement
                        if self.cur().kind == ";":
                            self.expect(";", None)
                    self.expect("}", None)
                else:
                    # Без скоби - парсираме до END
                    while self.cur().kind != "IDENT" or self.cur().value != "end":
                        if self.cur().kind == "EOF":
                            raise ParseError(
                                "Незавършен for цикъл (липсва 'end' или '}')"
                            )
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
            name: str | None = None  # type: ignore[no-redef]

            # Проверяваме какво следва след текущия токен
            peek_idx = self.i + 1
            if peek_idx < len(self.toks):
                next_tok = self.toks[peek_idx]
                # Ако следва ":", значи текущият токен е име на променлива
                if next_tok.kind == ":":
                    # Текущият токен е име на променлива, може да е и тип токен
                    if name_tok.kind == "IDENT":
                        name = self.expect("IDENT").value
                    elif name_tok.kind in (
                        "LIST",
                        "DICT",
                        "KW_LIST",
                        "KW_DICT",
                        "STRING",
                        "KW_STRING",
                    ):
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
                    elif name_tok.kind in (
                        "LIST",
                        "DICT",
                        "KW_LIST",
                        "KW_DICT",
                        "STRING",
                        "KW_STRING",
                    ):
                        # Името съвпада с тип, но не следва ":" - значи е име на променлива
                        name = name_tok.value
                        self.i += 1
                    else:
                        raise ParseError(
                            f"Очаквах identifier, получих {name_tok.kind}('{name_tok.value}')"
                        )
            else:
                # Няма следващ токен - третираме като идентификатор
                if name_tok.kind == "IDENT":
                    name = self.expect("IDENT").value
                elif name_tok.kind in (
                    "LIST",
                    "DICT",
                    "KW_LIST",
                    "KW_DICT",
                    "STRING",
                    "KW_STRING",
                ):
                    # Името съвпада с тип, но няма следващ токен - значи е име на променлива
                    name = name_tok.value
                    self.i += 1
                else:
                    raise ParseError(
                        f"Очаквах identifier, получих {name_tok.kind}('{name_tok.value}')"
                    )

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
            return ExprStmt(st.line, st.col, Call(st.line, st.col, Name(st.line, st.col, "покажи"), [expr]))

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
            if (
                len(module_name) >= 2
                and module_name[0] == module_name[-1]
                and module_name[0] in ('"', "'")
            ):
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

            # Създаваме Import statement
            from .ast import Import

            return Import(it.line, it.col, module_name, alias)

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

        # CONTINUE statement: продължи
        if self.cur().kind == "CONTINUE" or (
            self.cur().kind == "IDENT" and self.cur().value in ("продължи", "continue")
        ):
            if self.cur().kind == "CONTINUE":
                ct = self.expect("CONTINUE")
            else:
                ct = self.expect("IDENT")
            from .ast import Continue

            return Continue(ct.line, ct.col)

        # BREAK statement: прекъсни
        if self.cur().kind == "BREAK" or (
            self.cur().kind == "IDENT" and self.cur().value in ("прекъсни", "break")
        ):
            if self.cur().kind == "BREAK":
                bt = self.expect("BREAK")
            else:
                bt = self.expect("IDENT")
            from .ast import Break

            return Break(bt.line, bt.col)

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
        # Проверяваме дали е блок (отваряща скоба {)
        if self.cur().kind == "{":
            self.expect("{", None)
            block_body: list[Stmt] = []  # type: ignore[no-redef]
            while self.cur().kind != "}" and self.cur().kind != "EOF":
                block_body.append(self.statement())
                # Опционален ; след statement
                if self.cur().kind == ";":
                    self.expect(";", None)
            self.expect("}", None)
            from .ast import Block

            return Block(self.cur().line, self.cur().col, block_body)

        # Проверяваме дали е затваряща скоба } - това не е statement
        if self.cur().kind == "}":
            # Връщаме None, за да покажем че не можем да парсираме statement
            # Това ще бъде обработено от извикващия код
            raise ParseError(
                f"Неочаквана затваряща скоба '}}' на ред {self.cur().line}, колона {self.cur().col}"
            )

        # КРИТИЧНО: Проверяваме дали текущият token е statement keyword - ако е, значи има проблем
        # ТАЗИ ПРОВЕРКА ТРЯБВА ДА Е ПРЕДИ ВСИЧКИ ОПИТИ ЗА ПАРСИРАНЕ НА EXPRESSION!
        # Ако сме стигнали дотук, значи всички специални statements (IF, WHILE, FOR, LET, и т.н.) са проверени,
        # но ако текущият token е statement keyword, значи има проблем с предишния statement или с логиката на парсиране.
        statement_keywords = {
            "IF",
            "WHILE",
            "FOR",
            "LET",
            "RETURN",
            "CONTINUE",
            "BREAK",
            "IMPORT",
            "SHOW",
            "CLASS",
            "FUNC",
        }
        if self.cur().kind in statement_keywords:
            t = self.cur()
            src_line = (
                self.src.split("\n")[t.line - 1]
                if t.line <= len(self.src.split("\n"))
                else ""
            )
            pointer = " " * (t.col - 1) + "^" if t.col > 0 else "^"
            raise ParseError(
                f"Синтактична грешка на ред {t.line}, колона {t.col}:\n"
                f"{src_line}\n{pointer}\n"
                f"Неочакван token {t.kind}('{t.value}') - statement keyword не може да бъде израз. Възможно е предишният statement да не е завършен правилно или да има синтактична грешка."
            )

        # Проверяваме дали е EOF - ако е, не можем да парсираме expression statement
        if self.cur().kind == "EOF":
            t = self.cur()
            src_line = (
                self.src.split("\n")[t.line - 1]
                if t.line <= len(self.src.split("\n"))
                else ""
            )
            pointer = " " * (t.col - 1) + "^" if t.col > 0 else "^"
            raise ParseError(
                f"Синтактична грешка на ред {t.line}, колона {t.col}:\n"
                f"{src_line}\n{pointer}\n"
                f"Неочакван EOF - очаквах expression statement"
            )

        # Проверяваме дали е индексно присвояване: expr[index] = value
        # Парсираме expression, но спираме преди = (който не се парсира като бинарен оператор)
        # ЗАБЕЛЕЖКА: Тази проверка трябва да се изпълни САМО ако текущият token може да започне expression
        # Ако текущият token е statement keyword или EOF, НЕ опитваме да парсираме expression
        # (това вече е проверено по-горе, но за предпазливост проверяваме отново)
        expr_parsed = None
        if self.cur().kind not in statement_keywords and self.cur().kind != "EOF":
            saved_i = self.i
            try:
                # Парсираме expression с минимален приоритет (0), но спираме на =
                # = няма приоритет в lbp, така че няма да се парсира като бинарен оператор
                expr = self.expr_bp(0)
                expr_parsed = expr  # Запазваме парсирания expression
                # Проверяваме дали след expression има = и дали expression е Index или AttributeAccess
                if self.cur().kind == "OP" and self.cur().value == "=":
                    if isinstance(expr, Index):
                        # Индексно присвояване: expr[index] = value
                        from .ast import IndexAssign

                        eq_tok = self.expect("OP", "=")
                        value = self.expr_bp(0)
                        return IndexAssign(
                            expr.line, expr.col, expr.obj, expr.index, value
                        )
                    elif isinstance(expr, AttributeAccess):
                        # Attribute assignment: obj.attr = value
                        from .ast import AttributeAssign

                        eq_tok = self.expect("OP", "=")
                        value = self.expr_bp(0)
                        return AttributeAssign(
                            expr.line, expr.col, expr.obj, expr.attr, value
                        )
            except ParseError:
                # Ако получим ParseError, може би не е валиден expression
                # Връщаме се на запазената позиция и опитваме нормално парсиране
                self.i = saved_i
                expr_parsed = None

        # иначе – израз (нормално парсиране)
        # Ако вече сме парсирали expression в проверката за индексно присвояване, използваме го
        # В противен случай, парсираме expression отново
        if expr_parsed is not None:
            # Вече сме парсирали expression, използваме го
            return ExprStmt(expr_parsed.line, expr_parsed.col, expr_parsed)

        # ЗАБЕЛЕЖКА: Тази проверка трябва да се изпълни САМО ако текущият token може да започне expression
        # Ако текущият token е statement keyword или EOF, НЕ опитваме да парсираме expression
        # (това вече е проверено по-горе, но за предпазливост проверяваме отново)
        if self.cur().kind in statement_keywords or self.cur().kind == "EOF":
            # Това не трябва да се случи, защото вече сме проверили по-горе
            # Но ако се случи, хвърляме по-ясна грешка
            t = self.cur()
            src_line = (
                self.src.split("\n")[t.line - 1]
                if t.line <= len(self.src.split("\n"))
                else ""
            )
            pointer = " " * (t.col - 1) + "^" if t.col > 0 else "^"
            raise ParseError(
                f"Синтактична грешка на ред {t.line}, колона {t.col}:\n"
                f"{src_line}\n{pointer}\n"
                f"Неочакван token {t.kind}('{t.value}') - не може да бъде expression statement. Възможно е предишният statement да не е завършен правилно или да има синтактична грешка."
            )

        e = self.expr_bp(0)
        return ExprStmt(e.line, e.col, e)

    # Pratt parser
    def lbp(self, tok: Tok) -> int:
        # Logical operators (AND, OR, NOT) - lowest precedence
        if tok.kind == "AND":
            return 5  # и - най-нисък приоритет за логически оператори
        if tok.kind == "OR":
            return 4  # или - още по-нисък приоритет
        if tok.kind == "NOT":
            return 40  # не - унарен оператор, висок приоритет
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
                "?": 2,  # Тернарен оператор - много нисък приоритет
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

    def _parse_observe_block(self) -> ObservedBlock:
        start = self.expect("IDENT")
        tag = None
        context_expr = None

        if self.cur().kind == "STRING":
            tag = self.expect("STRING").value

        if self.cur().kind == "IDENT" and self.cur().value == "с":
            self.expect("IDENT")
            if self.cur().kind == "IDENT" and self.cur().value == "контекст":
                self.expect("IDENT")
            else:
                self.expect("IDENT", "контекст")
            context_expr = self.expr_bp(0)

        self.expect("{", None)
        body: List[Stmt] = []
        while self.cur().kind != "}" and self.cur().kind != "EOF":
            body.append(self.statement())
            if self.accept(";", None):
                pass
        self.expect("}", None)
        return ObservedBlock(start.line, start.col, tag, context_expr, body)

    def expr_bp(self, min_bp: int) -> Expr:
        t = self.cur()
        node: Expr  # Type annotation for all possible expr types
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
        elif t.kind == "NOT" or (t.kind == "IDENT" and t.value == "не"):
            # NOT оператор (prefix)
            self.i += 1
            from .ast import UnaryOp

            operand = self.expr_bp(50)  # Висок приоритет за prefix оператори
            node = UnaryOp(t.line, t.col, "не", operand)
        elif t.kind == "IDENT":
            self.i += 1
            # позволяваме директни повиквания на функции с Unicode име
            node = Name(t.line, t.col, t.value)
        elif t.kind == "MODULE":
            # MODULE токен (модул) - третираме като identifier
            self.i += 1
            node = Name(t.line, t.col, t.value)
        elif t.kind == "PRINT":
            # PRINT (печат) може да се използва като функция в изрази
            self.i += 1
            node = Name(t.line, t.col, "печат")
        elif t.kind == "IMPORT":
            # IMPORT (импортирай) може да се използва като функция в изрази: импортирай("модул")
            # Парсираме като Call expression
            self.i += 1
            # Очакваме ( за повикване
            if self.cur().kind != "(":
                raise ParseError(
                    f"Очаквах '(' след 'импортирай' на ред {t.line}, колона {t.col}"
                )
            lpar = self.expect("(", None)
            # Парсираме аргументите
            import_args: list[Expr] = []
            if self.cur().kind != ")":
                while True:
                    import_args.append(self.expr_bp(0))
                    if self.cur().kind == ",":
                        self.expect(",", None)
                    else:
                        break
            self.expect(")", None)
            # Създаваме Call expression с Name("импортирай") като func
            node = Call(t.line, t.col, Name(t.line, t.col, "импортирай"), import_args)
        elif t.kind == "KW_SELF" or (
            t.kind.startswith("KW_") and t.value in ("себе_си", "нов", "наследи")
        ):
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
            node = Call(t.line, t.col, Name(t.line, t.col, "__unary__-"), [operand])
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
            # Проверяваме за EOF преди опит за парсиране на infix/suffix оператори
            if self.cur().kind == "EOF":
                break
            t = self.cur()
            # object literal: ClassName { field: value, ... }
            # НЕ парсираме { като object literal, ако следва statement (не field: value)
            # Това предотвратява грешки при парсиране на while условие { ... }
            if t.kind == "{" and isinstance(node, Name):
                # Проверяваме дали следва { - това може да е object literal
                # За object literal, очакваме формат: идентификатор { поле: стойност, ... }
                # Но ако след { не следва field: value, значи това е блок, не object literal
                # За да разберем, проверяваме дали следва IDENT следвано от :
                peek_idx = self.i + 1
                is_object_literal = False
                if peek_idx < len(self.toks):
                    # Проверяваме дали след { следва IDENT или ключова дума, следвана от :
                    # или дали { е празно (тогава е object literal)
                    next_tok = self.toks[peek_idx]
                    if next_tok.kind == "}":
                        # Празен object literal
                        is_object_literal = True
                    elif next_tok.kind in (
                        "IDENT",
                        "STRING",
                    ) or next_tok.kind.startswith("KW_"):
                        # Проверяваме дали след IDENT/STRING/KW следва :
                        if peek_idx + 1 < len(self.toks):
                            after_next = self.toks[peek_idx + 1]
                            if after_next.kind == ":" or (
                                after_next.kind == "OP" and after_next.value == ":"
                            ):
                                is_object_literal = True

                if is_object_literal:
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
                    node = ObjectLiteral(
                        lcb.line, lcb.col, class_name=node.id, fields=fields
                    )
                    continue
                else:
                    # Не е object literal, спираме парсирането на expression
                    break
            # повикване: Име( args ) или obj.метод( args )
            if t.kind == "(" and (
                isinstance(node, Name) or isinstance(node, AttributeAccess)
            ):
                lpar = self.expect("(", None)
                args: List[Expr] = []
                if self.cur().kind != ")":
                    while True:
                        args.append(self.expr_bp(0))
                        if not self.accept(",", None):
                            break
                self.expect(")", None)
                # Запазваме node (Name или AttributeAccess) като func Expr
                # Не конвертираме AttributeAccess в низ, защото Call.func е Expr
                node = Call(lpar.line, lpar.col, node, args)
                # Проверяваме дали след function call има валиден оператор за expression
                # Ако следва statement keyword, EOF, или друг невалиден token, спираме цикъла
                if self.cur().kind == "EOF":
                    break
                # Проверяваме дали текущият token е statement keyword - ако е, спираме цикъла
                statement_keywords = {
                    "IF",
                    "WHILE",
                    "FOR",
                    "LET",
                    "RETURN",
                    "CONTINUE",
                    "BREAK",
                    "IMPORT",
                    "SHOW",
                    "CLASS",
                    "FUNC",
                }
                if self.cur().kind in statement_keywords:
                    break
                # Проверяваме дали текущият token е валиден оператор за expression
                # Валидни оператори: (, [, ., бинарни оператори (OP), и други валидни tokens
                # Ако НЕ е валиден оператор за expression (напр. IDENT, STRING, NUMBER, и т.н.), спираме цикъла
                # Но ако Е валиден оператор (напр. (, [, ., OP), продължаваме цикъла
                valid_continuation_tokens = {"(", "[", ".", "OP"}
                if self.cur().kind not in valid_continuation_tokens:
                    # Не е валиден оператор за expression, спираме цикъла
                    break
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
                elif self.cur().kind.startswith("KW_") and self.cur().value in (
                    "нов",
                    "наследи",
                ):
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
            # Тернарен оператор: условие ? истина : лъжа
            if t.kind == "OP" and t.value == "?":
                lbp = self.lbp(t)
                if lbp < min_bp:
                    break
                self.i += 1  # Пропускаме ?
                true_expr = self.expr_bp(0)  # Парсираме истинската стойност
                # Проверяваме за : (може да е ":" символ или "OP" с value ":")
                if self.cur().kind == ":":
                    self.i += 1  # Пропускаме :
                elif self.cur().kind == "OP" and self.cur().value == ":":
                    self.i += 1  # Пропускаме :
                else:
                    raise ParseError(
                        f"Очаквах ':' след '?' на ред {t.line}, колона {t.col}, получих {self.cur().kind}('{self.cur().value}')"
                    )
                false_expr = self.expr_bp(lbp)  # Парсираме лъжливата стойност
                # Конвертираме тернарен оператор към if-else expression
                # Използваме Call към специална функция или If expression (ако е налично)
                from .ast import If

                # За сега, използваме Call към "__ternary__" функция
                node = Call(
                    t.line,
                    t.col,
                    Name(t.line, t.col, "__ternary__"),
                    [node, true_expr, false_expr],
                )
                continue
            # Проверяваме за word operators (AND, OR, NOT)
            if t.kind in ("AND", "OR", "NOT"):
                lbp = self.lbp(t)
                if lbp < min_bp:
                    break
                op = t.value
                self.i += 1
                rhs = self.expr_bp(lbp + 1)
                # За word operators, използваме стойността на токена (напр. "и", "или", "не")
                node = Call(
                    t.line, t.col, Name(t.line, t.col, f"__binop__{op}"), [node, rhs]
                )
                continue

            if t.kind not in ("OP", "WORD_OP"):
                break
            # Не парсираме = като бинарен оператор в expressions (той се използва само в statements)
            if t.kind == "OP" and t.value == "=":
                break  # Спираме парсирането, за да може statement() да го обработи
            lbp = self.lbp(t)
            if lbp < min_bp:
                break
            op = t.value
            self.i += 1
            rhs = self.expr_bp(lbp + 1)
            # за 1.0-1α не строим бинарни възли; ще изпълним „на място"
            # чрез Call към специални имена, за да поддържаме простота в executor-а
            node = Call(
                t.line, t.col, Name(t.line, t.col, f"__binop__{op}"), [node, rhs]
            )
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
        if (
            self.cur().kind == "DICT"
            or self.cur().kind == "KW_DICT"
            or (self.cur().kind == "IDENT" and self.cur().value == "речник")
        ):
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
                    dict_tok.line,
                    dict_tok.col,
                    type_name="речник",
                    is_dict=True,
                    key_type=key_type,
                    value_type=value_type,
                )
            else:
                # Речник без generic аргументи
                return TypeAnnotation(dict_tok.line, dict_tok.col, type_name="речник")

        # Проверяваме за списък<тип>
        if (
            self.cur().kind == "LIST"
            or self.cur().kind == "KW_LIST"
            or (self.cur().kind == "IDENT" and self.cur().value == "списък")
        ):
            list_tok = self.cur()
            self.i += 1  # Преминаваме над типа

            # Проверяваме за generic аргументи
            if self.cur().kind == "OP" and self.cur().value == "<":
                self.expect("OP", "<")
                inner_type = self.parse_type_annotation()
                self.expect("OP", ">")
                return TypeAnnotation(
                    list_tok.line,
                    list_tok.col,
                    type_name="списък",
                    generic_args=[inner_type],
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
        if self.cur().kind == "IDENT" or (
            self.cur().kind == "STRING" and self.cur().value == "низ"
        ):
            type_tok = self.cur()
            type_name = type_tok.value
            # Проверяваме дали е известен тип
            known_types = {
                "цяло",
                "реално",
                "низ",
                "булев",
                "списък",
                "речник",
                "множество",
                "кортеж",
            }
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
        elif self.cur().kind in (
            "KW_NEW",
            "KW_SELF",
            "KW_INHERIT",
        ) or self.cur().value in ("нов", "себе_си", "наследи"):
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
                # Проверяваме дали не е }, за да не опитваме да парсираме } като statement
                if self.cur().kind == "}":
                    break
                try:
                    stmt = self.statement()
                    body.append(stmt)
                except ParseError:
                    # Ако получим ParseError (напр. за }), спираме парсирането
                    if self.cur().kind == "}":
                        break
                    raise
                # Опционален ; след statement
                if self.cur().kind == ";":
                    self.expect(";", None)
            self.expect("}", None)
        else:
            # Тяло без скоби - парсираме до "край функция" или "край"
            while self.cur().kind != "EOF":
                # Проверяваме дали следващият токен е "край функция"
                if self.cur().kind == "END":
                    # Проверяваме дали след "край" има "функция"
                    saved_i = self.i
                    self.i += 1  # Преминаваме над "край"
                    if self.cur().kind == "FUNC" or (
                        self.cur().kind == "IDENT" and self.cur().value == "функция"
                    ):
                        # Това е "край функция" - спираме парсирането
                        self.i = saved_i  # Връщаме се назад
                        break
                    else:
                        # Това е само "край" - не е за функция, парсираме го като statement
                        self.i = saved_i  # Връщаме се назад

                # Ако е END или ENDFUNCTION, спираме
                if self.cur().kind == "END" or self.cur().kind == "ENDFUNCTION":
                    break

                try:
                    body.append(self.statement())
                    # Опционален ; след statement
                    if self.cur().kind == ";":
                        self.expect(";", None)
                except ParseError as e:
                    # Ако получим ParseError и текущият токен е END/ENDFUNCTION, спираме
                    if self.cur().kind == "END" or self.cur().kind == "ENDFUNCTION":
                        break
                    raise
            # Приемаме "край функция" или "край"
            if self.cur().kind == "ENDFUNCTION":
                self.expect("ENDFUNCTION", None)
            elif self.cur().kind == "END":
                self.expect("END", None)
                # Ако след "край" има "функция", го консумираме
                if self.cur().kind == "FUNC" or (
                    self.cur().kind == "IDENT" and self.cur().value == "функция"
                ):
                    self.i += 1

        return Function(
            func_tok.line, func_tok.col, func_name, params, body, return_type
        )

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

                fields.append(
                    Field(
                        class_tok.line,
                        class_tok.col,
                        field_name,
                        field_type,
                        field_default,
                    )
                )

        self.expect("}", None)

        return Class(
            class_tok.line, class_tok.col, class_name, fields, methods, base_class
        )


def parse(src: str) -> Program:
    """Парсира изходен код и връща AST Program.

    За да получите диагностиките, използвайте parse_with_diagnostics().

    Args:
        src: Изходният код

    Returns:
        AST Program обект

    Raises:
        LexError: При лексикални грешки
        ParseError: При синтактични грешки (ако use_error_handler=False)
    """
    try:
        return Parser(src).parse()
    except (LexError, ParseError) as e:
        raise


def parse_with_diagnostics(src: str) -> tuple[Program, List]:
    """Парсира изходен код и връща AST Program и диагностиките.

    Args:
        src: Изходният код

    Returns:
        Tuple от (Program, List[Diagnostic])

    Raises:
        LexError: При лексикални грешки (ако use_error_handler=False)
    """
    from ..diagnostics import Diagnostic

    parser = Parser(src, use_error_handler=True)
    program = parser.parse()

    # Взимаме диагностиките от error handler
    diagnostics = parser.error_handler.get_diagnostics() if parser.error_handler else []

    return program, diagnostics
