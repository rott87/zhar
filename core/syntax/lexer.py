from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Tok:
    kind: str
    value: str
    line: int
    col: int


class LexError(SyntaxError):
    pass


WHITESPACE = " \t\r"
DIGITS = "0123456789"
IDENT_START_EXTRA = "_"
IDENT_CONT_EXTRA = "_0123456789"
# Python re \w покрива Unicode букви, но тук ще работим ръчно през .isalpha()
# позволяваме кирилица/латиница: str.isalpha() == True


def tokenize(src: str):
    i = 0
    line = 1
    col = 1
    n = len(src)
    lines = src.split("\n")

    def get_line_context(line_no, col_no):
        if 1 <= line_no <= len(lines):
            src_line = lines[line_no - 1]
            pointer = " " * (col_no - 1) + "^"
            return f"{src_line}\n{pointer}"
        return ""

    def peek(k=0):
        j = i + k
        return src[j] if j < n else ""

    def adv():
        nonlocal i, col
        ch = src[i]
        i += 1
        col += 1
        return ch

    def newline():
        nonlocal line, col
        line += 1
        col = 1

    while i < n:
        ch = peek()
        if ch == "\n":
            adv()
            newline()
            continue
        if ch in WHITESPACE:
            adv()
            continue
        # коментари: #... (само ако не е в контекст на bridge call), //..., или (* ... *)
        if ch == "#":
            # Проверяваме дали е коментар (# в началото на ред или след space)
            # или bridge operator (след идентификатор)
            start_col = col
            if col == 1 or (col > 1 and src[i - 1] in " \t"):
                # Коментар - четем до край на реда
                while i < n and peek() != "\n":
                    adv()
                continue
            else:
                # Bridge instance method separator
                adv()
                yield Tok("HASH", "#", line, start_col)
                continue
        if ch == "/" and (i + 1 < n) and src[i + 1] == "/":
            while i < n and peek() != "\n":
                adv()
            continue
        # Pascal-style коментари: (* ... *)
        if ch == "(" and (i + 1 < n) and src[i + 1] == "*":
            # Коментар (* ... *) - четем до *)
            adv()  # (
            adv()  # *
            depth = 1
            while i < n and depth > 0:
                if peek() == "*" and (i + 1 < n) and src[i + 1] == ")":
                    adv()  # *
                    adv()  # )
                    depth -= 1
                elif peek() == "(" and (i + 1 < n) and src[i + 1] == "*":
                    adv()  # (
                    adv()  # *
                    depth += 1
                elif peek() == "\n":
                    adv()
                    newline()
                else:
                    adv()
            continue
        # разделители и специални оператори
        if ch in "()[]{}:,;":
            start_col = col
            op = adv()
            # Проверяваме за :: (bridge namespace separator)
            if op == ":" and peek() == ":":
                op += adv()
                yield Tok("DOUBLE_COLON", op, line, start_col)
            else:
                yield Tok(ch, ch, line, start_col)
            continue
        # Точка като оператор за достъп до атрибути (не част от число)
        if ch == "." and (not peek().isdigit()):
            start_col = col
            adv()
            yield Tok("DOT", ".", line, start_col)
            continue
        # идентификатор (Unicode букви/подчертаване; не започва с цифра)
        # Включва математически символи като π, но само когато са част от идентификатор
        if ch.isalpha() or ch in IDENT_START_EXTRA or ch in "πℯ":
            start_col = col
            ident = [adv()]
            while i < n and (
                peek().isalpha() or peek() in IDENT_CONT_EXTRA or peek() in "πℯ∞"
            ):
                ident.append(adv())
            ident_str = "".join(ident)
            # Ключови думи - ЖАР 1.9.3 пълна българизация
            # Използваме KEYWORDS от keywords_generated.py за консистентност
            try:
                from core.keywords_generated import KEYWORDS as GENERATED_KEYWORDS

                # Мапваме KW_* токени към по-кратки имена за по-добра съвместимост
                keyword_map = {
                    "KW_IF": "IF",
                    "KW_ELSE": "ELSE",
                    "KW_WHILE": "WHILE",
                    "KW_FOR": "FOR",
                    "KW_IN": "IN",
                    "KW_FUNC": "FUNC",
                    "KW_RETURN": "RETURN",
                    "KW_TRY": "TRY",
                    "KW_CATCH": "CATCH",
                    "KW_FINALLY": "FINALLY",
                    "KW_THROW": "THROW",
                    "KW_AND": "AND",
                    "KW_OR": "OR",
                    "KW_NOT": "NOT",
                    "KW_THEN": "THEN",
                    "KW_ELIF": "ELIF",
                    "KW_LOOP": "LOOP",
                    "KW_FROM": "FROM",
                    "KW_TO": "TO",
                    "KW_STEP": "STEP",
                    "KW_EACH": "EACH",
                    "KW_METHOD": "METHOD",
                    "KW_CLASS": "CLASS",
                    "KW_INHERIT": "INHERIT",
                    "KW_VISIBILITY": "VISIBILITY",
                    "KW_INHERIT": "INHERIT",
                    "KW_LET": "LET",
                    "KW_VAL": "VAL",
                    "KW_CONST": "CONST",
                    "KW_STATIC": "STATIC",
                    "KW_PUBLIC": "PUBLIC",
                    "KW_PRIVATE": "PRIVATE",
                    "KW_PROTECTED": "PROTECTED",
                    "KW_TRUE": "TRUE",
                    "KW_FALSE": "FALSE",
                    "KW_NULL": "NULL",
                    "KW_NONE": "NONE",
                    "KW_EMPTY": "EMPTY",
                    "KW_BREAK": "BREAK",
                    "KW_CONTINUE": "CONTINUE",
                    "KW_EXIT": "EXIT",
                    "KW_STOP": "STOP",
                    "KW_WAIT": "WAIT",
                    "KW_MODULE": "MODULE",
                    "KW_IMPORT": "IMPORT",
                    "KW_AS": "AS",
                    "KW_ALL": "ALL",
                    "KW_EXPORT": "EXPORT",
                    "KW_ASSERT": "ASSERT",
                    "KW_TEST": "TEST",
                    "KW_VALIDATE": "VALIDATE",
                    "KW_LIST": "LIST",
                    "KW_DICT": "DICT",
                    "KW_SET": "SET",
                    "KW_TUPLE": "TUPLE",
                    "KW_STRING": "STRING",
                    "KW_OBJECT": "OBJECT",
                    "KW_INT": "KW_INT",  # Запазваме за type annotations
                    "KW_FLOAT": "KW_FLOAT",
                    "KW_BOOL": "KW_BOOL",
                    "KW_PRINT": "PRINT",
                    "KW_SHOW": "SHOW",
                    "KW_READ": "READ",
                    "KW_WRITE": "WRITE",
                    "KW_END": "END",
                }
                keywords = {}
                for key, value in GENERATED_KEYWORDS.items():
                    mapped = keyword_map.get(value, value)
                    keywords[key] = mapped
            except ImportError:
                # Fallback ако keywords_generated не е наличен
                keywords = {
                    # Основни (запазени)
                    "ако": "IF",
                    "иначе": "ELSE",
                    "докато": "WHILE",
                    "за": "FOR",
                    "в": "IN",
                    "функция": "FUNC",
                    "връщай": "RETURN",
                    "опитай": "TRY",
                    "хвани": "CATCH",
                    "накрая": "FINALLY",
                    "хвърли": "THROW",
                    "и": "AND",
                    "или": "OR",
                    "не": "NOT",
                    # НОВИ - Условни конструкции
                    "когато": "IF",
                    "щом": "IF",
                    "тогава": "THEN",
                    "иначе_ако": "ELIF",
                    "инак": "ELSE",
                    "другояче": "ELSE",
                    # НОВИ - Цикли
                    "повтаряй": "WHILE",
                    "цикъл": "LOOP",
                    "от": "FROM",
                    "до": "TO",
                    "със_стъпка": "STEP",
                    "всеки": "EACH",
                    "във": "IN",
                    # НОВИ - Функции
                    "процедура": "FUNC",
                    "подпрограма": "FUNC",
                    "метод": "METHOD",
                    "класа": "CLASS",
                    "наследи": "INHERIT",
                    "видимост": "VISIBILITY",
                    "наследяване": "INHERIT",
                    "полиморфизъм": "POLYMORPH",
                    # НОВИ - Променливи и типове
                    "нека": "LET",
                    "стойност": "VAL",
                    "константа": "CONST",
                    "статична": "STATIC",
                    "публичен": "PUBLIC",
                    "частен": "PRIVATE",
                    "защитен": "PROTECTED",
                    # НОВИ - Булеви стойности
                    "истина": "TRUE",
                    "лъжа": "FALSE",
                    "неопределено": "NULL",
                    "нищо": "NONE",
                    "празно": "EMPTY",
                    # НОВИ - Контролни структури
                    "прекъсни": "BREAK",
                    "продължи": "CONTINUE",
                    "излез": "EXIT",
                    "спри": "STOP",
                    "изчакай": "WAIT",
                    # НОВИ - Модули
                    "модул": "MODULE",
                    "импортирай": "IMPORT",
                    "като": "AS",
                    "всички": "ALL",
                    "експортирай": "EXPORT",
                    "кажи": "ASSERT",
                    "провери": "TEST",
                    "валидирай": "VALIDATE",
                    # НОВИ - Типове данни
                    "списък": "LIST",
                    "речник": "DICT",
                    "множество": "SET",
                    "кортеж": "TUPLE",
                    "низ": "STRING",
                    "обект": "OBJECT",
                    # Типове за type annotations
                    "цяло": "KW_INT",
                    "реално": "KW_FLOAT",
                    "булев": "KW_BOOL",
                    # НОВИ - Логически връзки
                    "също": "AND",
                    "освен": "EXCEPT",
                    "без": "WITHOUT",
                    # НОВИ - Сравнения думи (в keywords, ще се обработят като специални токени)
                    "между": "BETWEEN",
                    "съдържа": "CONTAINS",
                    "започва_с": "STARTSWITH",
                    "свършва_на": "ENDSWITH",
                    # НОВИ - Специални срички
                    "покажи": "SHOW",
                    "изпиши": "PRINT",
                    "прочети": "READ",
                    "запиши": "WRITE",
                    "запази": "SAVE",
                    "зареди": "LOAD",
                    "проверка": "CHECK",
                    "потвърди": "ASSERT",
                    # НОВИ - Завършващи думи
                    "край": "END",
                    "крайфункция": "ENDFUNCTION",
                    "крайако": "ENDIF",
                    "крайдокато": "ENDWHILE",
                    "краймодул": "ENDMODULE",
                }

            # Словни оператори - ЖАР 1.9.3
            word_operators = {
                # Аритметични
                "плюс": "+",
                "минус": "-",
                "умножено_по": "*",
                "разделено_на": "/",
                "на_степен": "**",
                "по": "*",
                "върху": "/",
                "остатък_от": "%",
                # Присвояване
                "е": "=",
                "става": "=",
                "приема": "=",
                "получава": "=",
                "се_задава_на": "=",
                "се_увеличава_с": "+=",
                "се_намалява_с": "-=",
                "се_умножава_по": "*=",
                "се_дели_на": "/=",
                # Инкремент/декремент
                "нагоре": "++",
                "надолу": "--",
                "плюс_едно": "++",
                "минус_едно": "--",
                # Сравнения
                "равно_на": "==",
                "различно_от": "!=",
                "по_голямо_от": ">",
                "по_малко_от": "<",
                "по_голямо_или_равно_на": ">=",
                "по_малко_или_равно_на": "<=",
                "поне": ">=",
                "най_много": "<=",
            }

            if ident_str in keywords:
                yield Tok(keywords[ident_str], ident_str, line, start_col)
            elif ident_str in word_operators:
                # Словни оператори се обработват като OP токени с правилната стойност
                yield Tok("OP", word_operators[ident_str], line, start_col)
            else:
                yield Tok("IDENT", ident_str, line, start_col)
            continue
        # оператори - разширени за ЖАР 1.9.3 (без π и ℯ които са в идентификаторите)
        # Включваме ? за тернарен оператор
        if ch in "+-*/%<>=!≡≠≤≥⟨⟩∧∨¬⊕√∑∏∞∈∉⊂∪∩→⇒⇔∴←:≈?":
            start_col = col
            op = adv()

            # Специални двойни оператори
            if peek() == "=" and op in "<>!=":
                op += adv()
            elif peek() == "=" and op in "+-*/%=":
                # позволяваме +=, -= и т.н.
                op += adv()
            elif peek() == "*" and op == "*":
                # ** за степенуване
                op += adv()
            elif peek() == "=" and op == ":":
                # := за присвояване
                op += adv()
            elif peek() == "+" and op == "+":
                # ++ за инкремент
                op += adv()
            elif peek() == "-" and op == "-":
                # -- за декремент
                op += adv()
            elif peek() == ">" and op == "-":
                # -> за return type annotation
                op += adv()
            elif op == "?":
                # Тернарен оператор: условие ? истина : лъжа
                # За сега, просто го токенизираме като оператор
                # Парсърът ще трябва да го обработва специално
                pass

            # Мапваме Unicode символи към техните ASCII еквиваленти
            unicode_ops = {
                "≡": "==",  # математическо равенство
                "≠": "!=",  # математическо неравенство
                "≤": "<=",  # по-малко или равно
                "≥": ">=",  # по-голямо или равно
                "⟨": "<",  # по-малко
                "⟩": ">",  # по-голямо
                "∧": "AND",  # логическо И
                "∨": "OR",  # логическо ИЛИ
                "¬": "NOT",  # логическо НЕ
                "⊕": "XOR",  # изключващо ИЛИ
                "√": "SQRT",  # корен квадратен
                "∑": "SUM",  # сума
                "∏": "PROD",  # произведение
                "∞": "INF",  # безкрайност
                "∈": "IN",  # принадлежи на
                "∉": "NOTIN",  # не принадлежи на
                "⊂": "SUBSET",  # подмножество
                "∪": "UNION",  # обединение
                "∩": "INTERSECT",  # пресичане
                "→": "ARROW",  # стрелка (Unicode)
                "⇒": "IMPLIES",  # следва
                "⇔": "IFF",  # ако и само ако
                "∴": "THEREFORE",  # следователно
                "←": "ASSIGN",  # присвояване
                "≈": "APPROX",  # приблизително равно
            }

            # Специален случай: -> за return type annotation (ASCII)
            if op == "->":
                yield Tok("OP", "->", line, start_col)
                continue

            if op in unicode_ops:
                yield Tok("OP", unicode_ops[op], line, start_col)
            else:
                yield Tok("OP", op, line, start_col)
            continue
        # низове
        if ch in "\"'":
            quote = adv()
            start_col = col - 1
            buf = []
            while True:
                if i >= n:
                    raise LexError(f"Незатворен низ @ {line}:{start_col}")
                c = adv()
                if c == quote:
                    break
                if c == "\\":
                    if i >= n:
                        raise LexError(f"Незаконен escape @ {line}:{col}")
                    e = adv()
                    buf.append(
                        {
                            "n": "\n",
                            "t": "\t",
                            "r": "\r",
                            '"': '"',
                            "'": "'",
                            "\\": "\\",
                        }.get(e, e)
                    )
                else:
                    buf.append(c)
            yield Tok("STRING", "".join(buf), line, start_col)
            continue
        # числа
        if ch.isdigit():
            start_col = col
            num = []
            dot_seen = False
            while i < n and (peek().isdigit() or (peek() == "." and not dot_seen)):
                if peek() == ".":
                    dot_seen = True
                num.append(adv())
            yield Tok("NUMBER", "".join(num), line, start_col)
            continue
        raise LexError(f"Непознат символ: {ch!r} @ {line}:{col}")
    yield Tok("EOF", "", line, col)
