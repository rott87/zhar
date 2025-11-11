# ЖАР C++ Core v3 - API Reference

## 📚 Преглед

Този документ описва публичните API-та на ЖАР C++ Core v3, включително:
- **C ABI** (`extern "C"`) - за FFI с други езици
- **C++ API** - за директна употреба в C++ код
- **Frontend API** - Lexer и Parser публични интерфейси

---

## 🔤 Frontend API (Lexer/Parser)

### Lexer API

**Публичен интерфейс:**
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

**Token типове:**
```cpp
// TokenKind enum - категоризирани стойности
enum class TokenKind : uint16_t {
    // Literals
    NUMBER, STRING, IDENTIFIER, BOOLEAN,
    
    // Keywords (виж token.h за пълен списък)
    KW_АКО, KW_НЕКА, KW_ФУНКЦИЯ, // ...
    
    // Operators
    OP_PLUS, OP_MINUS, OP_MULTIPLY, OP_DIVIDE, // ...
    
    // Symbols
    SYM_LPAREN, SYM_RPAREN, SYM_LBRACE, // ...
    
    // Special
    EOF_TOKEN, ERROR_TOKEN
};

// Token структура
struct Token {
    TokenKind kind;        // Тип на токена
    std::string value;     // Лексирана стойност
    Span span;             // Source location
    
    // Query methods
    bool is_keyword() const;
    bool is_operator() const;
    bool is_literal() const;
    bool is_symbol() const;
    
    // String representation
    std::string to_string() const;
};
```

**Договори:**
- **Token категории**: Literals (0x00-0x0F), Keywords (0x10-0xAF), Operators (0xE0-0xF6), Symbols (0xF7-0x101)
- **Keyword нормализация**: Фразови ключови думи (`иначе_ако`, `със_стъпка`) и алтернативни варианти (`когато`→`KW_АКО`)
- **Unicode поддръжка**: Идентификатори поддържат кирилица + ASCII + `_`
- **Escape последовательности**: `\n`, `\t`, `\r`, `\\`, `\"`, `\'`, `\0`, `\uXXXX`
- **Коментари**: Единични (`#`) и блокови (`(* ... *)`) с вложени
- **Error recovery**: Прескача до `;`, `}`, или нов ред при грешки

### Parser API

**Публичен интерфейс:**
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

**Expression приоритети (от най-нисък към най-висок):**
```
1. assignment      (x = value) - right-associative
2. logical_or     (или)
3. logical_and    (и)
4. equality       (==, !=)
5. comparison     (<, <=, >, >=)
6. term           (+, -)
7. factor         (*, /, %)
8. unary          (не, -, !)
9. call           (function calls, indexing, attribute access)
10. primary       (literals, identifiers, parentheses)
```

**Statement типове:**
- **Declarations**: `нека`, `константа`, `функция`
- **Control flow**: `ако`/`иначе`/`иначе_ако`, `докато`, `за ... в ...`
- **Functions**: `функция ... край`, `връщай`
- **I/O**: `печат(...)`
- **Modules**: `импортирай ... [като ...]`
- **Blocks**: `{ ... }`
- **Expressions**: expression statements

**Error recovery стратегии:**
- **Синхронизация**: Прескача токени до синхронизационна точка (`;`, `}`, или ключови думи)
- **Error collection**: Събира всички грешки вместо да спира при първата
- **Graceful degradation**: Връща частичен AST дори при грешки

**AST Node типове:**
```cpp
namespace zhar::frontend::ast {
    // Expressions
    class NumberExpr, StringExpr, BooleanExpr, IdentifierExpr;
    class BinaryExpr, UnaryExpr, CallExpr, AssignmentExpr;
    class IndexExpr, SliceExpr, AttributeAccessExpr;
    class ListExpr, DictExpr, NullExpr;
    
    // Statements
    class LetStmt, ConstStmt, PrintStmt;
    class IfStmt, WhileStmt, ForStmt;
    class FunctionStmt, ReturnStmt, ImportStmt;
    class BlockStmt, ExprStmt;
    
    // Program
    class Program;  // Root node
}
```

---

## 🔌 C ABI API (extern "C")

### Безопасен FFI интерфейс

Всички функции използват **C linkage** (`extern "C"`) за максимална съвместимост с различни езици и системи.

## API Функции

### Version

```c
const char* zhar_version(void);
```
Връща версията на библиотеката като C string (напр. "2.0.0").

---

### Vector Sum (i64)

```c
int64_t zhar_vector_sum_i64(const int64_t* data, size_t len);
```

**Параметри:**
- `data` - указател към масив от `int64_t`
- `len` - дължина на масива

**Връща:** Сумата на всички елементи

**Безопасност:** Връща 0 при `NULL` указател или `len == 0`

---

### Vector Sum (f64)

```c
double zhar_vector_sum_f64(const double* data, size_t len);
```

**Параметри:**
- `data` - указател към масив от `double`
- `len` - дължина на масива

**Връща:** Сумата на всички елементи

**Безопасност:** Връща 0.0 при `NULL` указател или `len == 0`

---

### Vector Dot Product (i64)

```c
int64_t zhar_vector_dot_i64(const int64_t* a, const int64_t* b, size_t len);
```

**Параметри:**
- `a` - указател към първи масив от `int64_t`
- `b` - указател към втори масив от `int64_t`
- `len` - дължина на масивите (трябва да са равни)

**Връща:** Dot product = Σ(a[i] * b[i])

**Безопасност:** Връща 0 при `NULL` указатели или `len == 0`

---

### Vector Dot Product (f64)

```c
double zhar_vector_dot_f64(const double* a, const double* b, size_t len);
```

**Параметри:**
- `a` - указател към първи масив от `double`
- `b` - указател към втори масив от `double`
- `len` - дължина на масивите (трябва да са равни)

**Връща:** Dot product = Σ(a[i] * b[i])

**Безопасност:** Връща 0.0 при `NULL` указатели или `len == 0`

---

### Vector Addition (i64) - In-place

```c
int zhar_vector_add_i64(int64_t* a, const int64_t* b, size_t len);
```

**Параметри:**
- `a` - указател към първи масив (модифицира се in-place)
- `b` - указател към втори масив (read-only)
- `len` - дължина на масивите (трябва да са равни)

**Връща:** 
- `0` при успех
- `-1` при грешка (NULL указатели или `len == 0`)

**Операция:** `a[i] = a[i] + b[i]` за всички `i`

---

### Vector Addition (f64) - In-place

```c
int zhar_vector_add_f64(double* a, const double* b, size_t len);
```

**Параметри:**
- `a` - указател към първи масив (модифицира се in-place)
- `b` - указател към втори масив (read-only)
- `len` - дължина на масивите (трябва да са равни)

**Връща:** 
- `0` при успех
- `-1` при грешка (NULL указатели или `len == 0`)

**Операция:** `a[i] = a[i] + b[i]` за всички `i`

---

### Vector Addition (i64) - Out-of-place

```c
int zhar_vector_add_i64_out(const int64_t* a, const int64_t* b, int64_t* out, size_t len);
```

**Параметри:**
- `a` - указател към първи масив (read-only)
- `b` - указател към втори масив (read-only)
- `out` - указател към изходен масив (записва се резултатът)
- `len` - дължина на масивите (трябва да са равни)

**Връща:** 
- `0` при успех
- `-1` при грешка (NULL указатели или `len == 0`)

**Операция:** `out[i] = a[i] + b[i]` за всички `i`

---

### Vector Addition (f64) - Out-of-place

```c
int zhar_vector_add_f64_out(const double* a, const double* b, double* out, size_t len);
```

**Параметри:**
- `a` - указател към първи масив (read-only)
- `b` - указател към втори масив (read-only)
- `out` - указател към изходен масив (записва се резултатът)
- `len` - дължина на масивите (трябва да са равни)

**Връща:** 
- `0` при успех
- `-1` при грешка (NULL указатели или `len == 0`)

**Операция:** `out[i] = a[i] + b[i]` за всички `i`

---

## Оптимизации

### По подразбиране (Release build)

- **`-O3`** - максимални оптимизации
- **`-march=native`** - CPU-специфични инструкции
- **`-fPIC`** - Position Independent Code (за shared libraries)
- **`-fvisibility=hidden`** - скриване на символи (по-малък binary, по-бързо зареждане)

### OpenMP паралелизация

Активира се автоматично за масиви > 10000 елемента (ако OpenMP е включен).

**Включване:**
```bash
cmake .. -DZHAR_ENABLE_OPENMP=ON
```

---

## Примерна употреба (C)

```c
#include "zhar_cpp_core.h"
#include <stdio.h>

int main() {
    // Version
    printf("Version: %s\n", zhar_version());
    
    // Vector sum
    int64_t data[] = {1, 2, 3, 4, 5};
    int64_t sum = zhar_vector_sum_i64(data, 5);
    printf("Sum: %ld\n", sum);  // 15
    
    // Dot product
    int64_t a[] = {1, 2, 3};
    int64_t b[] = {4, 5, 6};
    int64_t dot = zhar_vector_dot_i64(a, b, 3);
    printf("Dot: %ld\n", dot);  // 32 (1*4 + 2*5 + 3*6)
    
    // Vector add (in-place)
    int64_t x[] = {1, 2, 3};
    int64_t y[] = {10, 20, 30};
    zhar_vector_add_i64(x, y, 3);
    // x is now [11, 22, 33]
    
    // Vector add (out-of-place)
    int64_t result[3];
    zhar_vector_add_i64_out(a, b, result, 3);
    // result is [5, 7, 9]
    
    return 0;
}
```

---

## Безопасност

- Всички функции проверяват за `NULL` указатели
- Празни масиви (`len == 0`) се обработват безопасно
- Няма buffer overflow рискове (използва се `len` параметър)
- Read-only параметри са маркирани с `const`
- Всички функции са thread-safe (ако не се модифицират общи данни)

---

## Производителност

- **Малки масиви (< 10000)**: Последователна обработка (по-нисък overhead)
- **Големи масиви (≥ 10000)**: Автоматична OpenMP паралелизация
- **SIMD оптимизации**: Чрез `-march=native` компилаторът използва векторни инструкции
- **Cache-friendly**: Последователен достъп до паметта

---

## 🔧 C++ API (Modern C++)

### Compiler API (v3)

```cpp
#include "v3/include/zhar/v3/compiler.h"

namespace zhar::v3 {
    class Compiler {
    public:
        Compiler();
        
        // Compile source to ZIR
        expected<ir::ZirProgram, Error> compile(const std::string& source);
        
        // Get errors
        const std::vector<Error>& get_errors() const;
    };
    
    // Convenience function
    inline expected<ir::ZirProgram, Error> compile_to_zir(const std::string& source);
}
```

**Използване:**
```cpp
using namespace zhar::v3;

Compiler compiler;
auto result = compiler.compile("нека x = 10");

if (result.has_value()) {
    auto zir = result.value();
    // Use ZIR...
} else {
    auto error = result.error();
    std::cerr << error.message << std::endl;
}
```

### Frontend C ABI

```c
#include "ffi/c_abi_frontend.h"

// Lex source code
ZharFrontendResult zhar_lex(const char* source);
ZharTokenArrayHandle zhar_result_get_tokens(ZharFrontendResult result);

// Parse source code
ZharFrontendResult zhar_parse(const char* source);
ZharASTHandle zhar_result_get_ast(ZharFrontendResult result);
```

**Използване:**
```c
// Lex
ZharFrontendResult lex_result = zhar_lex("нека x = 10");
if (lex_result.success == 1) {
    ZharTokenArrayHandle tokens = zhar_result_get_tokens(lex_result);
    // Use tokens...
    zhar_token_array_destroy(tokens);
}

// Parse
ZharFrontendResult parse_result = zhar_parse("нека x = 10");
if (parse_result.success == 1) {
    ZharASTHandle ast = zhar_result_get_ast(parse_result);
    // Use AST...
    zhar_ast_destroy(ast);
}
```

---

## 📋 Договори и гаранции

### Lexer договори

1. **Token последователност**: Всеки токен има уникален `TokenKind` и `Span`
2. **EOF гаранция**: Винаги завършва с `EOF_TOKEN`
3. **Error recovery**: Продължава tokenization дори при грешки
4. **Unicode поддръжка**: Идентификатори поддържат UTF-8 (кирилица)
5. **Keyword нормализация**: Алтернативни варианти се нормализират към стандартни `TokenKind` стойности

### Parser договори

1. **Expression приоритети**: Строго спазване на приоритетната таблица
2. **Associativity**: 
   - Assignment: right-associative (`x = y = 10` → `x = (y = 10)`)
   - Всички останали: left-associative
3. **Error recovery**: Продължава парсирането дори при грешки
4. **AST валидност**: Връща `nullptr` само при критични грешки
5. **Span tracking**: Всеки AST node има валиден `Span`

### Error handling договори

1. **Error codes**: Категоризирани по компонент (LEX_*, PARSE_*, TYPE_*, RUNTIME_*)
2. **Error collection**: Събира всички грешки, не спира при първата
3. **Error recovery**: Автоматична синхронизация до безопасни точки
4. **Error reporting**: Структурирани съобщения с source location

---

**ЖАР C++ Core v3** - Пълна компилаторна архитектура с публични API-та! 🚀



