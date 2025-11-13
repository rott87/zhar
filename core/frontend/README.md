# Фронтенд за ЖАР

Фронтендът е отговорен за парсиране и типова проверка на ЖАР код, и генериране на типизиран IR.

## Архитектура

```
ЖАР код
  ↓
[Парсер] → AST
  ↓
[Typechecker] → Типизиран AST
  ↓
[IR Generator] → Типизиран IR
  ↓
(предава се на бекенда)
```

## Компоненти

### `FrontendCompiler`

Основният клас за фронтенд компилация:

```python
from core.frontend import FrontendCompiler

compiler = FrontendCompiler(strict_types=True)
typed_ir, errors = compiler.compile(source_code, filename="program.zhar")
```

### `TypedIR`

Типизираното междинно представяне съдържа:
- Инструкции с типова информация
- Функции с типизирани параметри и връщани типове
- Глобални типове
- Константи и имена

### `compile_to_typed_ir()`

Удобна функция за компилация:

```python
from core.frontend import compile_to_typed_ir

typed_ir, errors = compile_to_typed_ir(
    source_code,
    filename="program.zhar",
    strict_types=True
)
```

## Типизиран IR

Типизираният IR съдържа типова информация за всички изрази и statements:

- `TypedIRInstruction` - инструкция с типова информация
- `TypedIRFunction` - функция с типизирани параметри
- `TypedIRProgram` - цялата програма

Това позволява на бекенда да генерира оптимизиран код.

