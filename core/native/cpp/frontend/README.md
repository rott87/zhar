# ЖАР C++ Core - Frontend

Този директорий съдържа frontend компонентите на ЖАР компилатора: лексер, парсър и AST дефиниции.

## Структура

```
frontend/
├── lexer/          # Лексер (tokenization)
│   ├── token.h     # Token дефиниции и TokenKind enum
│   └── lexer.cpp   # Lexer имплементация
├── parser/         # Парсър (AST generation)
│   ├── parser.h    # Parser клас дефиниция
│   └── parser.cpp  # Parser имплементация
└── ast/            # AST node definitions
    ├── node.h      # AST node дефиниции (Expr, Stmt, Program)
    └── node.cpp    # AST node имплементации
```

## Компоненти

### Lexer (`lexer/`)

**Файлове:**
- `token.h` - Дефиниции на `Token`, `TokenKind` enum, и `Lexer` клас
- `lexer.cpp` - Имплементация на лексера

**Функционалност:**
- Tokenization на ЖАР source code
- Поддръжка на български ключови думи
- Source location tracking (Span)
- Error reporting при лексиране

**Използване:**
```cpp
#include "frontend/lexer/token.h"

zhar::frontend::Lexer lexer(source_code);
auto tokens = lexer.tokenize();
if (lexer.has_errors()) {
    // Handle errors
}
```

### Parser (`parser/`)

**Файлове:**
- `parser.h` - `Parser` клас дефиниция
- `parser.cpp` - Parser имплементация

**Функционалност:**
- Recursive descent parser
- Генерира AST от токени
- Error recovery и синхронизация
- Поддръжка на всички ЖАР statement и expression типове

**Използване:**
```cpp
#include "frontend/parser/parser.h"

zhar::frontend::Parser parser(tokens);
auto program = parser.parse();
if (parser.has_errors()) {
    // Handle errors
}
```

### AST (`ast/`)

**Файлове:**
- `node.h` - AST node дефиниции
- `node.cpp` - AST node имплементации

**AST Node Types:**

**Expressions:**
- `NumberExpr` - Числови литерали
- `StringExpr` - Низови литерали
- `BooleanExpr` - Булеви литерали
- `IdentifierExpr` - Идентификатори
- `BinaryExpr` - Бинарни операции
- `UnaryExpr` - Унарни операции
- `CallExpr` - Извиквания на функции
- `AssignmentExpr` - Присвоявания

**Statements:**
- `LetStmt` - Декларации (`нека`)
- `PrintStmt` - Печат
- `IfStmt` - Условни конструкции
- `WhileStmt` - Цикли
- `ReturnStmt` - Връщане на стойност
- `FunctionStmt` - Дефиниции на функции
- `ExprStmt` - Expression statements
- `Program` - Root node

**Използване:**
```cpp
#include "frontend/ast/node.h"

using namespace zhar::frontend::ast;

// Traverse AST
for (const auto& stmt : program->statements) {
    // Process statement
}
```

## Namespace структура

```cpp
namespace zhar {
    namespace frontend {
        // Lexer, Parser, Token, TokenKind
        namespace ast {
            // AST nodes
        }
    }
}
```

## Зависимости

- `diagnostics/error.h` - За структурирани грешки и `Span`
- Стандартни C++ библиотеки: `<string>`, `<vector>`, `<memory>`, `<cctype>`

## Бележки

- Всички компоненти използват `Span` за source location tracking
- Error handling е структуриран чрез `Error` и `ErrorCode`
- AST nodes са immutable и използват `std::unique_ptr` за ownership
- Парсърът поддържа error recovery чрез синхронизация

