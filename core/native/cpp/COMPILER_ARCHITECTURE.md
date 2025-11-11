# ЖАР C++ Core v2 - Компилаторна архитектура

## 📋 Резюме

Пълна компилаторна архитектура за ЖАР с:
- **Frontend**: Лексер → Парсър → AST
- **Semantics**: Типизатор, Резолвер, Проверки
- **IR (ZIR)**: Междинно представяне, сериализуемо (binary/JSON)
- **Backend**: VM (threaded interpreter) + кука за JIT
- **FFI/ABI**: Стабилен extern "C" слой; отгоре C++ API със std::expected
- **Interop**: Rust/Go/Python говорят с ядрото през C ABI
- **Диагностика**: Структурирани грешки (код, диапазон, съобщение, нотки)

## 🏗️ Компоненти

### 1. Frontend: Lexer → Parser → AST

**Lexer** (`frontend/lexer/token.h`):
- Tokenization на ЖАР код
- Поддръжка на български ключови думи
- Source location tracking (Span)

**Parser** (`frontend/parser/parser.h`):
- Recursive descent parser
- Генерира AST от токени
- Error recovery

**AST** (`frontend/ast/node.h`):
- Типобезопасни node типове
- Expressions: Number, String, Boolean, Identifier, Binary, Unary, Call
- Statements: Let, Print, If, While, Return, Function
- Program root node

### 2. Semantics: Typecheck + Resolver

**Resolver** (`semantics/resolver/resolver.h`):
- Name resolution (scopes)
- Variable binding
- Function resolution
- Scope management (global, function, block)

**TypeChecker** (`semantics/typecheck/typechecker.h`):
- Type inference
- Type checking
- Type errors с локация

### 3. IR: ZIR (ЖАР Intermediate Representation)

**ZIR** (`ir/zir/zir.h`):
- Platform-independent representation
- Instruction set (PUSH, LOAD, STORE, arithmetic, control flow)
- Сериализация: binary (compact) и JSON (human-readable)

### 4. Backend: VM + JIT Hook

**VM** (`backend/vm/vm.h`):
- Threaded interpreter (direct dispatch)
- Stack-based execution
- Value representation (number, string, boolean, null)
- Variable management (globals, locals)

**JIT Hook** (`backend/vm/vm.h`):
- Интерфейс за бъдещ JIT компилатор
- Hot path detection
- Code generation hook

### 5. FFI/ABI: C ABI + C++ API

**C ABI** (`ffi/c_abi.h`):
- Стабилен `extern "C"` интерфейс
- Opaque handles за type safety
- C-compatible структури
- Versioned API

**C++ API** (`ffi/cpp_api.h`):
- Modern C++ (C++17+)
- `std::expected<T, Error>` за error handling
- RAII, move semantics
- Type-safe интерфейс

### 6. Диагностика: Структурирани грешки

**Error** (`diagnostics/error.h`):
- ErrorCode enum (LEX_*, PARSE_*, TYPE_*, RUNTIME_*)
- Span (source location: line, col, byte offset)
- Message (human-readable)
- Notes (допълнителни бележки)

## 🔄 Pipeline

```
Source Code
    ↓
[Lexer] → Tokens
    ↓
[Parser] → AST
    ↓
[Resolver] → Resolved AST
    ↓
[TypeChecker] → Typed AST
    ↓
[ZIR Generator] → ZIR
    ↓
[VM] → Execution
```

## 📝 Примерна употреба

### C++ API
```cpp
#include "ffi/cpp_api.h"

auto result = zhar::compile("нека x = 10\nпечат x");
if (result.has_value()) {
    auto program = result.value();
    program.execute();
} else {
    auto error = result.error();
    std::cerr << error.message << std::endl;
}
```

### C ABI (Rust/Go/Python)
```c
#include "ffi/c_abi.h"

ZharCompilerHandle compiler = zhar_compiler_create();
ZharResultHandle result = zhar_compile(compiler, "нека x = 10");
ZharResult res = zhar_result_get(result);

if (res.success) {
    zhar_program_execute(res.program);
} else {
    printf("Error: %s\n", res.error.message);
}
```

## 🚧 Статус на имплементацията

### ✅ Създадени (Headers/Interfaces):
- Diagnostics (error.h)
- Frontend (lexer, parser, AST headers)
- Semantics (resolver, typechecker headers)
- IR (ZIR header)
- Backend (VM header)
- FFI (C ABI + C++ API headers)

### ⏳ За имплементация (Source files):
- Lexer implementation
- Parser implementation
- AST node implementations
- Resolver implementation
- TypeChecker implementation
- ZIR serialization/deserialization
- VM threaded interpreter
- C ABI implementation
- C++ API implementation

## 🔧 Следващи стъпки

1. Имплементиране на Lexer
2. Имплементиране на Parser
3. Имплементиране на AST nodes
4. Имплементиране на Resolver
5. Имплементиране на TypeChecker
6. Имплементиране на ZIR generator
7. Имплементиране на VM
8. Имплементиране на FFI слоя
9. Тестове за всеки компонент

---

**ЖАР C++ Core v2** - Пълна компилаторна архитектура! 🚀


