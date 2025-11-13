# Фронтенд и Бекенд Архитектура

## Преглед

ЖАР е разделен на два основни компонента:

1. **Фронтенд** (Python) - парсер + typechecker → типизиран IR
2. **Бекенд** (Rust ядро) - компилира IR → байткод или native код

## Архитектура

```
┌─────────────────────────────────────────────────────────────┐
│                    ЖАР Код (source)                         │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  ФРОНТЕНД (Python)                                          │
│  ┌──────────┐  ┌──────────────┐  ┌──────────────────┐    │
│  │ Парсер   │→ │ Typechecker  │→ │ IR Generator      │    │
│  │          │  │              │  │                   │    │
│  │ AST      │  │ Типизиран AST│  │ Типизиран IR      │    │
│  └──────────┘  └──────────────┘  └──────────────────┘    │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ↓
                    ┌───────────────┐
                    │ Типизиран IR │
                    └───────┬───────┘
                            │
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  БЕКЕНД (Rust ядро)                                         │
│  ┌──────────────────────────────────────────────────────┐ │
│  │         BackendCompiler                               │ │
│  └───────────────────┬──────────────────────────────────┘ │
│                      │                                      │
│        ┌─────────────┴─────────────┐                       │
│        ↓                           ↓                       │
│  ┌─────────────┐           ┌──────────────┐               │
│  │ VM Байткод  │           │ Native код   │               │
│  │             │           │ (AOT)         │               │
│  │ - Бърз      │           │ - Максимална  │               │
│  │   старт     │           │   скорост     │               │
│  │ - REPL      │           │ - .exe/.so/   │               │
│  │ - Скриптове  │           │   .dll        │               │
│  └─────────────┘           └──────────────┘               │
└─────────────────────────────────────────────────────────────┘
```

## Фронтенд

### Компоненти

1. **Парсер** (`core/syntax/parser.py`)
   - Парсира ЖАР код → AST
   - Поддръжка на български ключови думи
   - Source location tracking

2. **Typechecker** (`core/typecheck_v3.py`, `core/static_type_checker.py`)
   - Статична типова проверка
   - Типова инференция
   - Генерира типизиран AST

3. **IR Generator** (`core/frontend/compiler.py`)
   - Генерира типизиран IR от типизиран AST
   - Типова информация за всички изрази

### Използване

```python
from core.frontend import compile_to_typed_ir

source = """
нека x: число = 10
печат x
"""

typed_ir, errors = compile_to_typed_ir(source, strict_types=True)

if errors:
    for error in errors:
        print(f"Грешка: {error}")
else:
    # Типизираният IR е готов за бекенда
    print("Успешна компилация!")
```

## Бекенд

### Компоненти

1. **BackendCompiler** (`core/backend/compiler.py`)
   - Приема типизиран IR
   - Компилира към целева платформа

2. **Целеви платформи** (`core/backend/targets.py`)
   - `VM_BYTECODE` - байткод за ЖАР-VM
   - `NATIVE_EXE` - .exe файл (Windows)
   - `NATIVE_SO` - .so файл (Linux)
   - `NATIVE_DLL` - .dll файл (Windows)
   - `NATIVE_DYLIB` - .dylib файл (macOS)

### Използване

#### VM Байткод (бърз старт, REPL, скриптове)

```python
from core.frontend import compile_to_typed_ir
from core.backend import compile_ir_to_bytecode

# Фронтенд
typed_ir, errors = compile_to_typed_ir(source)
if errors:
    exit(1)

# Бекенд → байткод
bytecode = compile_ir_to_bytecode(typed_ir, optimize=True)

# Изпълни в VM
from core.vm import VM
vm = VM()
result = vm.run(bytecode)
```

#### Native код (AOT, максимална скорост)

```python
from core.frontend import compile_to_typed_ir
from core.backend import compile_ir_to_native, CompilationTarget

# Фронтенд
typed_ir, errors = compile_to_typed_ir(source)
if errors:
    exit(1)

# Бекенд → native код
target = CompilationTarget.native_exe(
    output_path="program.exe",
    optimize=True
)
native_code = compile_ir_to_native(typed_ir, target)

# Запиши native код
with open("program.exe", "wb") as f:
    f.write(native_code)
```

## Предимства

### Разделение на отговорности

- **Фронтенд** се фокусира върху парсиране и типова проверка
- **Бекенд** се фокусира върху генериране на оптимизиран код

### Гъвкавост

- Един фронтенд може да генерира IR за различни бекенди
- Бекендът може да компилира IR към различни целеви платформи

### Производителност

- **VM Байткод** - бързо стартиране, подходящ за REPL и скриптове
- **Native код** - максимална скорост, подходящ за production приложения

### Типова безопасност

- Типовата информация в IR позволява на бекенда да генерира оптимизиран код
- Compile-time проверки гарантират типова безопасност

## Бъдещи подобрения

- [ ] Пълна имплементация на IR Generator
- [ ] AOT компилация чрез Rust ядро
- [ ] Оптимизации базирани на типова информация
- [ ] Cross-compilation поддръжка
- [ ] Link-time оптимизации

