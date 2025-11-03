# ЖАР VM v3 — Инструкционен набор

Версия: 0.1-α

## Code обект
- `consts: list` — константи
- `names: list[str]` — табл. с имена
- `instrs: list[Instruction]` — инструкции
- `argnames: list[str]|None` — имена на аргументи (за функции)
- `name: str` — име на кода

## Инструкции

- `LOAD_CONST idx` — push consts[idx]
- `LOAD_NAME idx` — push locals[name] или globals[name]
- `STORE_NAME idx` — locals[name] = pop()

Арифметика/сравнения:
- `BINARY_ADD|SUB|MUL|DIV|MOD|POW`
- `COMPARE_OP op` — op ∈ {`==`,`!=`,`<`,`>`,`<=`,`>=`}
- `UNARY_NOT`

Управление на поток:
- `JUMP tgt`
- `JUMP_IF_FALSE tgt`
- `RETURN` — pop() → връщане

Функции/вградени:
- `MAKE_FUNCTION cidx` — константа е `Code` за тяло
- `CALL nargs` — извикване на Function/Callable
- `PRINT` — pop() и печат

## Семантика
- Стекова машина; всички операции работят върху върха на стека.
- Истина: както в Python (`VM.truth`).
- Грешки: непознато име → NameError; неподдържан оператор → RuntimeError.

## Разширения (чернова)
- Извикване с именовани аргументи (планирано)
- Exception обекти и try/catch (планирано)
- GC: минимална стратегия — rely-on-Python (в този релийз)
