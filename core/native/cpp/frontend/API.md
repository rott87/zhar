# ЖАР C++ Core - Frontend API Reference

## 📚 Преглед

Frontend API предоставя публични интерфейси за лексиране и парсиране на ЖАР код.

## 🔤 Lexer API

### Публичен интерфейс

```cpp
#include "frontend/lexer/token.h"

namespace zhar::frontend {
    class Lexer {
    public:
        explicit Lexer(const std::string& source);
        
        // Tokenize целия source code
        std::vector<Token> tokenize();
        
        // Tokenize следващия токен
        Token next_token();
        
        // Error reporting
        bool has_errors() const;
        const std::vector<Error>& get_errors() const;
    };
}
```

### Token типове

```cpp
// TokenKind enum - категоризирани uint16_t стойности
enum class TokenKind : uint16_t {
    // Literals (0x00-0x0F)
    NUMBER = 0x00,
    STRING = 0x01,
    IDENTIFIER = 0x02,
    BOOLEAN = 0x03,
    
    // Keywords - Контролни структури (0x10-0x1F)
    KW_АКО = 0x10,
    KW_ИНАЧЕ = 0x11,
    KW_ИНАЧЕ_АКО = 0x12,
    KW_ТОГАВА = 0x13,
    KW_ДОКАТО = 0x14,
    KW_ЗА = 0x15,
    KW_В = 0x16,
    KW_КРАЙ = 0x17,
    
    // Keywords - Логически оператори (0x20-0x2F)
    KW_И = 0x20,
    KW_ИЛИ = 0x21,
    KW_НЕ = 0x22,
    
    // Keywords - Функции (0x30-0x3F)
    KW_ФУНКЦИЯ = 0x30,
    KW_ВРЪЩАЙ = 0x32,
    KW_КРАЙФУНКЦИЯ = 0x33,
    
    // Keywords - Декларации (0x40-0x4F)
    KW_НЕКА = 0x40,
    KW_КОНСТАНТА = 0x42,
    
    // Operators (0xE0-0xF6)
    OP_PLUS = 0xE0,
    OP_MINUS = 0xE1,
    OP_MULTIPLY = 0xE2,
    OP_DIVIDE = 0xE3,
    OP_ASSIGN = 0xE8,
    OP_EQ = 0xEE,
    OP_NE = 0xEF,
    OP_LT = 0xF0,
    OP_LE = 0xF1,
    OP_GT = 0xF2,
    OP_GE = 0xF3,
    OP_AND = 0xF4,
    OP_OR = 0xF5,
    OP_NOT = 0xF6,
    
    // Symbols (0xF7-0x101)
    SYM_LPAREN = 0xF7,
    SYM_RPAREN = 0xF8,
    SYM_LBRACE = 0xF9,
    SYM_RBRACE = 0xFA,
    SYM_LBRACKET = 0xFB,
    SYM_RBRACKET = 0xFC,
    SYM_COMMA = 0xFD,
    SYM_SEMICOLON = 0xFE,
    SYM_COLON = 0xFF,
    SYM_DOT = 0x100,
    SYM_ARROW = 0x101,
    
    // Special (0x1FF+)
    EOF_TOKEN = 0x1FF,
    ERROR_TOKEN = 0x1FE
};

// Token структура
struct Token {
    TokenKind kind;        // Тип на токена
    std::string value;     // Лексирана стойност
    Span span;             // Source location (line, col, byte)
    
    // Query methods
    bool is_keyword() const;
    bool is_operator() const;
    bool is_literal() const;
    bool is_symbol() const;
    bool is_special() const;
    
    // String representation
    std::string to_string() const;
    static const char* kind_to_string(TokenKind kind);
    static std::string kind_to_display_string(TokenKind kind);
    
    // Comparison
    bool operator==(const Token& other) const;
    bool operator!=(const Token& other) const;
};
```

### Договори

#### Token категории

- **Literals** (0x00-0x0F): NUMBER, STRING, IDENTIFIER, BOOLEAN
- **Keywords** (0x10-0xAF): Контролни структури, логически оператори, функции, декларации, типове, цикли, класове, I/O
- **Operators** (0xE0-0xF6): Аритметични, присвояване, сравнение, логически
- **Symbols** (0xF7-0x101): Скоби, запетаи, точки, стрелки
- **Special** (0x1FF+): EOF_TOKEN, ERROR_TOKEN

#### Keyword нормализация

Фразови ключови думи:
- `иначе_ако` → `KW_ИНАЧЕ_АКО`
- `със_стъпка` → `KW_СЪС_СТЪПКА`
- `крайфункция` → `KW_КРАЙФУНКЦИЯ`
- `крайдокато` → `KW_КРАЙДОКАТО`

Алтернативни варианти:
- `когато`/`щом` → `KW_АКО`
- `инак`/`другояче` → `KW_ИНАЧЕ`
- `повтаряй` → `KW_ДОКАТО`
- `във` → `KW_В`
- `процедура`/`подпрограма` → `KW_ФУНКЦИЯ`

#### Unicode поддръжка

- **Идентификатори**: кирилица + ASCII + `_`
- **Низове**: UTF-8 с escape последовательности
- **Escape последовательности**: `\n`, `\t`, `\r`, `\\`, `\"`, `\'`, `\0`, `\uXXXX`

#### Коментари

- **Единични**: `#` до края на реда
- **Блокови**: `(* ... *)` с поддръжка на вложени коментари

#### Позиции (Span)

```cpp
struct Span {
    uint32_t start_line;   // 1-based
    uint32_t start_col;    // 1-based
    uint32_t end_line;     // 1-based
    uint32_t end_col;      // 1-based
    uint32_t start_pos;    // Byte offset, 0-based
    uint32_t end_pos;      // Byte offset, 0-based
    
    bool is_valid() const;
    bool contains(const Span& other) const;
    uint32_t length() const;
    std::string to_string() const;
};
```

#### Error стратегии

- **LEX_UNEXPECTED_CHAR**: При неочакван символ - добавя грешка и прескача до синхронизационна точка
- **LEX_UNTERMINATED_STRING**: При незавършен низ - добавя грешка
- **LEX_INVALID_ESCAPE**: При невалиден escape - добавя грешка
- **LEX_UNTERMINATED_COMMENT**: При незавършен блоков коментар - добавя грешка

**Error recovery**: Прескача до `;`, `}`, или нов ред

---

## 🔧 Parser API

### Публичен интерфейс

```cpp
#include "frontend/parser/parser.h"

namespace zhar::frontend {
    class Parser {
    public:
        explicit Parser(const std::vector<Token>& tokens);
        
        // Parse токените в AST
        std::unique_ptr<ast::Program> parse();
        
        // Error reporting
        bool has_errors() const;
        const std::vector<Error>& get_errors() const;
    };
}
```

### Expression приоритети

**Приоритетна таблица (от най-нисък към най-висок):**

| Приоритет | Оператор | Associativity | Описание |
|-----------|----------|--------------|----------|
| 1 (най-нисък) | `=` | Right | Присвояване |
| 2 | `или` | Left | Логическо ИЛИ |
| 3 | `и` | Left | Логическо И |
| 4 | `==`, `!=` | Left | Равенство |
| 5 | `<`, `<=`, `>`, `>=` | Left | Сравнение |
| 6 | `+`, `-` | Left | Събиране/изваждане |
| 7 | `*`, `/`, `%` | Left | Умножение/деление |
| 8 | `не`, `-`, `!` | Right | Унарни оператори |
| 9 | `()`, `[]`, `.` | Left | Извиквания, индексиране, атрибути |
| 10 (най-висок) | Literals, identifiers | - | Primary изрази |

**Примери:**
```zhar
1 + 2 * 3        // → 1 + (2 * 3) = 7
1 + 2 < 5        // → (1 + 2) < 5 = true
истина и лъжа или истина  // → (истина и лъжа) или истина = true
x = y = 10       // → x = (y = 10)
```

### Statement типове

**Declarations:**
- `нека идентификатор = израз` → `LetStmt`
- `константа идентификатор = израз` → `ConstStmt`
- `функция име(параметри) ... край` → `FunctionStmt`

**Control flow:**
- `ако условие тогава ... [иначе ...] край` → `IfStmt`
- `докато условие ... край` → `WhileStmt`
- `за идентификатор в израз ... край` → `ForStmt`

**Functions:**
- `връщай [израз]` → `ReturnStmt`

**I/O:**
- `печат(израз)` → `PrintStmt`

**Modules:**
- `импортирай "модул" [като алиас]` → `ImportStmt`

**Blocks:**
- `{ statements }` → `BlockStmt`

**Expressions:**
- `израз` → `ExprStmt`

### Error recovery стратегии

**Синхронизация точки:**
1. `;` - край на statement
2. `}` - край на блок
3. Ключови думи: `функция`, `нека`, `константа`, `ако`, `докато`, `за`, `връщай`, `печат`, `импортирай`, `край`

**Error collection:**
- Събира всички грешки вместо да спира при първата
- Връща частичен AST дори при грешки
- `has_errors()` показва дали има грешки

**Graceful degradation:**
- При грешка в statement: пропуска statement-а и продължава
- При грешка в expression: връща dummy expression (NumberExpr(0.0))
- При критична грешка: връща `nullptr` за statement

### AST Node типове

**Expressions:**
```cpp
namespace zhar::frontend::ast {
    class NumberExpr;          // Числови литерали
    class StringExpr;           // Низови литерали
    class BooleanExpr;          // Булеви литерали
    class IdentifierExpr;       // Идентификатори
    class BinaryExpr;           // Бинарни операции
    class UnaryExpr;            // Унарни операции
    class CallExpr;             // Извиквания на функции
    class AssignmentExpr;       // Присвоявания
    class IndexExpr;            // Индексиране (obj[index])
    class SliceExpr;            // Slice (obj[start:end:step])
    class AttributeAccessExpr;  // Attribute access (obj.attr)
    class ListExpr;             // Списъци ([...])
    class DictExpr;             // Речници ({key: value})
    class NullExpr;             // Null литерали
}
```

**Statements:**
```cpp
class LetStmt;          // нека
class ConstStmt;         // константа
class PrintStmt;         // печат
class IfStmt;           // ако/иначе
class WhileStmt;         // докато
class ForStmt;          // за ... в ...
class FunctionStmt;      // функция
class ReturnStmt;       // връщай
class ImportStmt;       // импортирай
class BlockStmt;        // { ... }
class ExprStmt;         // expression statement
```

**Program:**
```cpp
class Program {
    std::vector<std::unique_ptr<Stmt>> statements;
    Span span;
};
```

---

## 📋 Договори и гаранции

### Lexer договори

1. **Token последователност**: Всеки токен има уникален `TokenKind` и `Span`
2. **EOF гаранция**: Винаги завършва с `EOF_TOKEN`
3. **Error recovery**: Продължава tokenization дори при грешки
4. **Unicode поддръжка**: Идентификатори поддържат UTF-8 (кирилица)
5. **Keyword нормализация**: Алтернативни варианти се нормализират към стандартни `TokenKind` стойности
6. **Position tracking**: Прецизно tracking на line/col/byte за всеки токен

### Parser договори

1. **Expression приоритети**: Строго спазване на приоритетната таблица
2. **Associativity**: 
   - Assignment: right-associative (`x = y = 10` → `x = (y = 10)`)
   - Всички останали: left-associative
3. **Error recovery**: Продължава парсирането дори при грешки
4. **AST валидност**: Връща `nullptr` само при критични грешки
5. **Span tracking**: Всеки AST node има валиден `Span`
6. **Statement parsing**: Поддържа всички statement типове според EBNF

### Error handling договори

1. **Error codes**: Категоризирани по компонент (LEX_*, PARSE_*, TYPE_*, RUNTIME_*)
2. **Error collection**: Събира всички грешки, не спира при първата
3. **Error recovery**: Автоматична синхронизация до безопасни точки
4. **Error reporting**: Структурирани съобщения с source location

---

## 🔄 Използване

### Пример: Lexer

```cpp
#include "frontend/lexer/token.h"

using namespace zhar::frontend;

std::string source = "нека x = 10";
Lexer lexer(source);
auto tokens = lexer.tokenize();

if (lexer.has_errors()) {
    for (const auto& error : lexer.get_errors()) {
        std::cerr << error.message << std::endl;
    }
}

for (const auto& token : tokens) {
    std::cout << token.to_string() << std::endl;
}
```

### Пример: Parser

```cpp
#include "frontend/parser/parser.h"
#include "frontend/lexer/token.h"

using namespace zhar::frontend;
namespace ast = zhar::frontend::ast;

std::string source = "нека x = 10\nнека y = 20\nнека сума = x + y";

Lexer lexer(source);
auto tokens = lexer.tokenize();

Parser parser(tokens);
auto program = parser.parse();

if (parser.has_errors()) {
    for (const auto& error : parser.get_errors()) {
        std::cerr << error.message << std::endl;
    }
}

if (program) {
    for (const auto& stmt : program->statements) {
        std::cout << stmt->to_string() << std::endl;
    }
}
```

---

**ЖАР C++ Core Frontend** - Пълна документация на публичните API-та! 🚀

