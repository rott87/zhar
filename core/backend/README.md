# ЖАР Backend

Бекенд компилатор за ЖАР - компилира типизиран IR към байткод или native код.

## Архитектура

```
Изходен код (.zhar)
        ↓
    Фронтенд (Lexer → Parser → AST → TypeCheck)
        ↓
    Типизиран IR
        ↓
    BackendCompiler
        ↓
  ┌─────┴─────┐
  ▼           ▼
Bytecode   Native (AOT)
 (VM)      (Rust/C++)
```

## API

### Legacy API (v1)

```python
from core.backend import BackendCompiler, CompilationTarget

compiler = BackendCompiler()
target = CompilationTarget.vm_bytecode()
bytecode, native_code, error = compiler.compile(typed_ir, target)
```

### Нов API (v2)

```python
from core.backend import BackendCompiler, CompilationTarget, BackendResult

compiler = BackendCompiler()
target = CompilationTarget.vm_bytecode()
result: BackendResult = compiler.compile_with_result(typed_ir, target)

if result.success:
    if result.has_bytecode:
        # Използвай result.bytecode
        pass
    elif result.has_native_code:
        # Използвай result.native_code
        pass
else:
    print(f"Грешка: {result.error}")
    print(f"Код: {result.error_code}")
```

## Типове

### BackendResult

Структуриран резултат от компилация:

```python
@dataclass
class BackendResult:
    bytecode: Optional[Any] = None      # Генериран байткод
    native_code: Optional[bytes] = None  # Генериран native код
    error: Optional[str] = None          # Грешка
    error_code: Optional[BackendErrorCode] = None
    diagnostics: list[Diagnostic] = []   # Warnings, hints
    ir_version: str = "1"
    target: Optional[str] = None
    duration_ms: Optional[float] = None
```

Полезни свойства:
- `result.success` - дали компилацията е успешна
- `result.has_bytecode` - дали има байткод
- `result.has_native_code` - дали има native код
- `result.has_warnings` - дали има предупреждения

### BackendErrorCode

Кодове за грешки:

| Код | Описание |
|-----|----------|
| `UNKNOWN` | Неизвестна грешка |
| `INTERNAL` | Вътрешна грешка |
| `INVALID_IR` | Невалиден IR |
| `IR_VERSION_MISMATCH` | Несъвместима IR версия |
| `RUST_BACKEND_UNAVAILABLE` | Rust backend не е наличен |
| `AOT_COMPILATION_FAILED` | AOT компилация неуспешна |
| `BYTECODE_GENERATION_FAILED` | Генериране на байткод неуспешно |
| `UNSUPPORTED_TARGET` | Неподдържана целева платформа |

### Diagnostic

Диагностично съобщение:

```python
@dataclass
class Diagnostic:
    level: str  # "error", "warning", "info", "hint"
    message: str
    line: Optional[int] = None
    column: Optional[int] = None
    file: Optional[str] = None
    suggestion: Optional[str] = None
```

## Targets

### VM Bytecode

```python
target = CompilationTarget.vm_bytecode(optimize=True)
```

### Native EXE

```python
target = CompilationTarget.native_exe(
    output_path="output.exe",
    optimize=True,
)
```

### Native SO/DLL

```python
target = CompilationTarget.native_so(output_path="lib.so")
target = CompilationTarget.native_dll(output_path="lib.dll")
```

## CLI

### Legacy команда (build)

```bash
zhar build program.zhar --platform exe
```

### Нова команда (backend-compile)

```bash
# Bytecode
zhar backend-compile program.zhar

# Native EXE
zhar backend-compile --target native-exe program.zhar

# JSON изход
zhar backend-compile --json program.zhar

# Verbose
zhar backend-compile -v program.zhar
```

## Utilities

### serialize_ir

Сериализира IR с версия:

```python
from core.backend.utils import serialize_ir, deserialize_ir

data = serialize_ir(typed_ir)  # bytes с ir_version
ir_dict, version = deserialize_ir(data)
```

### get_backend_info

Информация за налични backend-и:

```python
from core.backend.utils import get_backend_info

info = get_backend_info()
# {'python_vm': True, 'rust_aot': False, 'ir_version': '1'}
```

## Тестове

```bash
pytest tests/backend/test_backend_compiler.py -v
```

## Бележки

- **Обратна съвместимост**: Старият `compile()` метод е запазен
- **IR версия**: Текущата версия е "1"
- **Rust backend**: Изисква компилиран `zhar_core` модул
