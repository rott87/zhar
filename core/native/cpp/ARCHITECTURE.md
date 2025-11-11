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

#### 1.1 Lexer (Tokenization)

**Публични типове:**
```cpp
namespace zhar::frontend {
    // Token kinds - категоризирани uint16_t стойности
    enum class TokenKind : uint16_t {
        // Literals (0x00-0x0F)
        NUMBER = 0x00,
        STRING = 0x01,
        IDENTIFIER = 0x02,
        BOOLEAN = 0x03,
        
        // Keywords (0x10-0xAF) - категоризирани по функционалност
        KW_АКО = 0x10,           // Контролни структури
        KW_НЕКА = 0x40,          // Декларации
        KW_ФУНКЦИЯ = 0x30,       // Функции
        // ... (виж token.h за пълен списък)
        
        // Operators (0xE0-0xF6)
        OP_PLUS = 0xE0,          // Аритметични
        OP_EQ = 0xEE,            // Сравнение
        OP_AND = 0xF4,           // Логически
        
        // Symbols (0xF7-0x101)
        SYM_LPAREN = 0xF7,
        SYM_SEMICOLON = 0xFE,
        // ...
        
        // Special (0x1FF+)
        EOF_TOKEN = 0x1FF,
        ERROR_TOKEN = 0x1FE
    };
    
    // Token структура
    struct Token {
        TokenKind kind;           // Тип на токена
        std::string value;        // Лексираната стойност
        Span span;                // Source location (line, col, byte)
        
        // Query methods
        bool is_keyword() const;
        bool is_operator() const;
        bool is_literal() const;
        bool is_symbol() const;
        
        // String representation
        std::string to_string() const;
    };
    
    // Lexer клас
    class Lexer {
    public:
        explicit Lexer(const std::string& source);
        
        std::vector<Token> tokenize();
        Token next_token();
        
        bool has_errors() const;
        const std::vector<Error>& get_errors() const;
    };
}
```

**Договори и списъци токени:**

1. **Token категории:**
   - **Literals** (0x00-0x0F): NUMBER, STRING, IDENTIFIER, BOOLEAN
   - **Keywords** (0x10-0xAF): Контролни структури, логически оператори, функции, декларации, типове, цикли, класове, I/O
   - **Operators** (0xE0-0xF6): Аритметични, присвояване, сравнение, логически
   - **Symbols** (0xF7-0x101): Скоби, запетаи, точки, стрелки
   - **Special** (0x1FF+): EOF_TOKEN, ERROR_TOKEN

2. **Keyword нормализация:**
   - Фразови ключови думи: `иначе_ако`, `със_стъпка`, `крайфункция`, `крайдокато`
   - Алтернативни варианти:
     - `когато`/`щом` → `KW_АКО`
     - `инак`/`другояче` → `KW_ИНАЧЕ`
     - `повтаряй` → `KW_ДОКАТО`
     - `във` → `KW_В`
     - `процедура`/`подпрограма` → `KW_ФУНКЦИЯ`

3. **Unicode-first поддръжка:**
   - Идентификатори: кирилица + ASCII + `_`
   - Низове: UTF-8 с escape последовательности (`\n`, `\t`, `\r`, `\\`, `\"`, `\'`, `\0`, `\uXXXX`)

4. **Коментари:**
   - Единични: `#` до края на реда
   - Блокови: `(* ... *)` с поддръжка на вложени коментари

5. **Позиции (Span):**
   - `start_line`, `start_col`, `end_line`, `end_col` (1-based)
   - `start_pos`, `end_pos` (byte offsets, 0-based)

**Error стратегии:**
- При неочакван символ: добавя `LEX_UNEXPECTED_CHAR` грешка и прескача до синхронизационна точка (`;`, `}`, нов ред)
- При незавършен низ: добавя `LEX_UNTERMINATED_STRING` грешка
- При невалиден escape: добавя `LEX_INVALID_ESCAPE` грешка
- При незавършен блоков коментар: добавя `LEX_UNTERMINATED_COMMENT` грешка

#### 1.2 Parser (AST Generation)

**Публични типове:**
```cpp
namespace zhar::frontend {
    class Parser {
    public:
        explicit Parser(const std::vector<Token>& tokens);
        
        std::unique_ptr<ast::Program> parse();
        
        bool has_errors() const;
        const std::vector<Error>& get_errors() const;
    };
}
```

**Договори и приоритети:**

1. **Expression приоритети (от най-нисък към най-висок):**
   ```
   assignment      (най-нисък приоритет, right-associative)
   logical_or      (или)
   logical_and     (и)
   equality        (==, !=)
   comparison      (<, <=, >, >=)
   term            (+, -)
   factor          (*, /, %)
   unary           (не, -, !)
   call            (function calls, indexing, attribute access)
   primary         (literals, identifiers, parentheses)
   ```

2. **Statement типове:**
   - **Declarations**: `нека`, `константа`, `функция`
   - **Control flow**: `ако`/`иначе`/`иначе_ако`, `докато`, `за ... в ...`
   - **Functions**: `функция ... край`, `връщай`
   - **I/O**: `печат(...)`
   - **Modules**: `импортирай ... [като ...]`
   - **Blocks**: `{ ... }`
   - **Expressions**: expression statements

3. **Error recovery стратегии:**
   - **Синхронизация**: Прескача токени до синхронизационна точка:
     - `;` (край на statement)
     - `}` (край на блок)
     - Ключови думи: `функция`, `нека`, `ако`, `докато`, `за`, `връщай`, `печат`, `край`
   - **Error reporting**: Събира всички грешки вместо да спира при първата
   - **Graceful degradation**: Връща частичен AST дори при грешки

4. **AST node типове:**
   - **Expressions**: NumberExpr, StringExpr, BooleanExpr, IdentifierExpr, BinaryExpr, UnaryExpr, CallExpr, AssignmentExpr, IndexExpr, SliceExpr, AttributeAccessExpr, ListExpr, DictExpr, NullExpr
   - **Statements**: LetStmt, ConstStmt, PrintStmt, IfStmt, WhileStmt, ForStmt, FunctionStmt, ReturnStmt, ImportStmt, BlockStmt, ExprStmt
   - **Program**: Root node съдържащ vector от statements

**AST:**
- Типобезопасни node типове (polymorphic с virtual destructors)
- Span информация (source location) за всеки node
- Immutable структури (използват `std::unique_ptr` за ownership)
- Visitor pattern ready (virtual `to_string()` за debugging)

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


