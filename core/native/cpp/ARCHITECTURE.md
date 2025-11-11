# ЖАР C++ Core v2 - Архитектура

## 🏗️ Обща архитектура

```
┌─────────────┐    ┌────────────┐    ┌─────────────┐    ┌──────────────┐
│ ЖАР Source  │───▶│   Lexer    │───▶│   Parser    │───▶│     AST      │
│   Code      │    │            │    │             │    │              │
└─────────────┘    └────────────┘    └─────────────┘    └──────────────┘
                                                                   │
┌─────────────┐    ┌────────────┐    ┌─────────────┐               │
│  Execution  │◀───│   VM/JIT   │◀───│     ZIR     │◀──────────────┘
│   Result    │    │            │    │             │
└─────────────┘    └────────────┘    └─────────────┘
         ▲
         │
    ┌─────────┐
    │   FFI   │◀─── Rust/Go/Python (C ABI)
    └─────────┘
```

## 📁 Структура на модулите

```
core/native/cpp/
├── frontend/
│   ├── lexer/          # Лексер (tokenization)
│   ├── parser/          # Парсър (AST generation)
│   └── ast/             # AST node definitions
├── semantics/
│   ├── typecheck/       # Типизатор
│   └── resolver/        # Резолвер (scopes, names)
├── ir/
│   ├── zir/             # ZIR (ЖАР Intermediate Representation)
│   └── serialization/   # Binary/JSON сериализация
├── backend/
│   ├── vm/              # Threaded interpreter
│   └── jit/             # JIT кука (за бъдещо разширение)
├── ffi/                  # FFI/ABI интерфейс
│   ├── c_abi.h          # extern "C" слой
│   └── cpp_api.h        # C++ API със std::expected
├── diagnostics/          # Структурирани грешки
└── zhar_cpp_core.h      # Главен header
```

## 🔄 Pipeline

### 1. Frontend: Lexer → Parser → AST

**Lexer:**
- Tokenization на ЖАР код
- Поддръжка на български ключови думи
- Позиции (line, column) за диагностика

**Parser:**
- Recursive descent parser
- Генерира AST от токени
- Error recovery

**AST:**
- Типобезопасни node типове
- Span информация (source location)
- Immutable структури

### 2. Semantics: Typecheck + Resolver

**Resolver:**
- Name resolution (scopes)
- Variable binding
- Function resolution

**Typecheck:**
- Type inference
- Type checking
- Type errors

### 3. IR: ZIR (ЖАР Intermediate Representation)

**ZIR:**
- Platform-independent representation
- Оптимизации на ниво IR
- Сериализуемо (binary/JSON)

**Serialization:**
- Binary формат (compact, fast)
- JSON формат (human-readable, debugging)

### 4. Backend: VM + JIT Hook

**VM (Threaded Interpreter):**
- Direct threaded dispatch
- Stack-based execution
- Горещи пътеки оптимизирани

**JIT Hook:**
- Кука за бъдещ JIT компилатор
- Hot path detection
- Code generation interface

### 5. FFI/ABI: C ABI + C++ API

**C ABI (extern "C"):**
- Стабилен интерфейс
- Rust/Go/Python interop
- Versioned API

**C++ API:**
- `std::expected<T, Error>` за error handling
- Modern C++ (C++17+)
- RAII, move semantics

### 6. Diagnostics: Structured Errors

**Error Structure:**
```cpp
struct Error {
    ErrorCode code;
    Span range;           // Source location
    std::string message;
    std::vector<Note> notes;  // Допълнителни бележки
};
```

**Error Codes:**
- Lexer errors (LEX_*)
- Parser errors (PARSE_*)
- Type errors (TYPE_*)
- Runtime errors (RUNTIME_*)

## 🔌 Interop

### Rust
```rust
extern "C" {
    fn zhar_compile(source: *const c_char) -> *mut ZharResult;
}
```

### Go
```go
// #cgo LDFLAGS: -lzhar_cpp_core
import "C"
```

### Python
```python
from ctypes import CDLL
lib = CDLL("libzhar_cpp_core.so")
```

## 🚀 Използване

### C++ API
```cpp
#include "ffi/cpp_api.h"

auto result = zhar::compile("нека x = 10");
if (result.has_value()) {
    auto program = result.value();
    // ...
} else {
    auto error = result.error();
    std::cerr << error.message << std::endl;
}
```

### C ABI
```c
#include "ffi/c_abi.h"

ZharResult* result = zhar_compile("нека x = 10");
if (result->success) {
    // ...
} else {
    printf("Error: %s\n", result->error.message);
}
```

---

**ЖАР C++ Core v2** - Пълна компилаторна архитектура! 🚀

