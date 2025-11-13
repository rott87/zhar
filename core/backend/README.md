# Бекенд за ЖАР

Бекендът (Rust ядро) компилира типизиран IR към:
- **Байткод за ЖАР-VM** - за бързо стартиране, REPL, скриптове
- **Native код (AOT)** - за .exe/.so/.dll, максимална скорост

## Архитектура

```
Типизиран IR (от фронтенда)
  ↓
[BackendCompiler]
  ↓
┌─────────────────┬──────────────────┐
│   VM Байткод    │   Native код     │
│  (бърз старт)   │   (AOT, скорост)  │
└─────────────────┴──────────────────┘
```

## Компоненти

### `BackendCompiler`

Основният клас за бекенд компилация:

```python
from core.backend import BackendCompiler, CompilationTarget

compiler = BackendCompiler()
target = CompilationTarget.vm_bytecode(optimize=True)
bytecode, native_code, error = compiler.compile(typed_ir, target)
```

### `CompilationTarget`

Целева конфигурация за компилация:

```python
from core.backend import CompilationTarget

# VM байткод
target = CompilationTarget.vm_bytecode(optimize=True)

# Native .exe
target = CompilationTarget.native_exe(
    output_path="program.exe",
    optimize=True
)

# Native .so
target = CompilationTarget.native_so(
    output_path="program.so",
    optimize=True
)
```

### `compile_ir_to_bytecode()`

Удобна функция за компилация към байткод:

```python
from core.backend import compile_ir_to_bytecode

bytecode = compile_ir_to_bytecode(typed_ir, optimize=True)
```

### `compile_ir_to_native()`

Удобна функция за AOT компилация:

```python
from core.backend import compile_ir_to_native, CompilationTarget

target = CompilationTarget.native_exe(output_path="program.exe")
native_code = compile_ir_to_native(typed_ir, target)
```

## Целеви платформи

- `VM_BYTECODE` - Байткод за ЖАР-VM
- `NATIVE_EXE` - .exe файл (Windows)
- `NATIVE_SO` - .so файл (Linux)
- `NATIVE_DLL` - .dll файл (Windows)
- `NATIVE_DYLIB` - .dylib файл (macOS)

## Използване

```python
from core.frontend import compile_to_typed_ir
from core.backend import compile_ir_to_bytecode, compile_ir_to_native, CompilationTarget

# 1. Фронтенд: ЖАР код → типизиран IR
source = "нека x = 10\nпечат x"
typed_ir, errors = compile_to_typed_ir(source)

if errors:
    print("Грешки:", errors)
    exit(1)

# 2. Бекенд: типизиран IR → байткод (за VM)
bytecode = compile_ir_to_bytecode(typed_ir, optimize=True)

# Или: типизиран IR → native код (AOT)
target = CompilationTarget.native_exe(output_path="program.exe")
native_code = compile_ir_to_native(typed_ir, target)
```

