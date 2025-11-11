# ЖАР C++ Core - Diagnostics

Този директорий съдържа системата за диагностика (структурирани грешки) на ЖАР компилатора.

## Структура

```
diagnostics/
├── error.h    # Error, ErrorCode, Span дефиниции
└── error.cpp  # Error имплементации
```

## Компоненти

### Error System

**Файлове:**
- `error.h` - Дефиниции на `Error`, `ErrorCode`, `Span`, `Note`
- `error.cpp` - Имплементации на методите на `Error`

**Основни типове:**

#### `Span` - Source Location
```cpp
struct Span {
    uint32_t start_line;
    uint32_t start_col;
    uint32_t end_line;
    uint32_t end_col;
    uint32_t start_pos;  // Byte offset
    uint32_t end_pos;    // Byte offset
};
```

#### `ErrorCode` - Error Categories
```cpp
enum class ErrorCode : uint32_t {
    // Lexer errors (0x0000-0x0FFF)
    LEX_UNEXPECTED_CHAR = 0x0001,
    LEX_UNTERMINATED_STRING = 0x0002,
    LEX_INVALID_NUMBER = 0x0003,
    
    // Parser errors (0x1000-0x1FFF)
    PARSE_UNEXPECTED_TOKEN = 0x1001,
    PARSE_UNEXPECTED_EOF = 0x1002,
    PARSE_MISSING_SEMICOLON = 0x1003,
    PARSE_MISSING_BRACE = 0x1004,
    PARSE_INVALID_EXPRESSION = 0x1005,
    
    // Type errors (0x2000-0x2FFF)
    TYPE_MISMATCH = 0x2001,
    // ... и др.
};
```

#### `Error` - Structured Error
```cpp
class Error {
    ErrorCode code;
    Span range;
    std::string message;
    std::vector<Note> notes;
    
    std::string to_string() const;
    std::string format_with_source(const std::string& source) const;
};
```

#### `Note` - Additional Context
```cpp
struct Note {
    Span range;
    std::string message;
};
```

## Използване

### Създаване на грешка
```cpp
#include "diagnostics/error.h"

using namespace zhar;

// Създаване на грешка
Error error(
    ErrorCode::PARSE_UNEXPECTED_TOKEN,
    Span(1, 5, 1, 10, 0, 5),
    "Очаквах ')'"
);

// Добавяне на нотка
error.notes.push_back(Note(
    Span(1, 1, 1, 4, 0, 3),
    "Отворих '(' тук"
));
```

### Форматиране на грешка
```cpp
// Просто string представяне
std::string msg = error.to_string();

// Форматиране с source code
std::string formatted = error.format_with_source(source_code);
// Извежда:
// Error 4097: Очаквах ')' at 1:5
// нека x = 10
//      ^~~~~
// Note: Отворих '(' тук
```

### Error Collections
```cpp
std::vector<Error> errors;

// Добавяне на грешки
errors.push_back(Error(...));

// Проверка за грешки
if (!errors.empty()) {
    for (const auto& err : errors) {
        std::cerr << err.to_string() << std::endl;
    }
}
```

## Error Code Ranges

- **0x0000-0x0FFF**: Lexer errors
- **0x1000-0x1FFF**: Parser errors
- **0x2000-0x2FFF**: Type errors
- **0x3000-0x3FFF**: Resolver errors
- **0x4000-0x4FFF**: IR generation errors
- **0x5000-0x5FFF**: VM execution errors
- **0x6000-0x6FFF**: Serialization errors

## Интеграция

Diagnostics системата се използва от:
- **Lexer** - за лексиране грешки
- **Parser** - за парсиране грешки
- **TypeChecker** - за типови грешки
- **Resolver** - за name resolution грешки
- **ZIR Generator** - за IR generation грешки
- **VM** - за execution грешки

## Бележки

- Всички грешки включват `Span` за source location
- Грешките могат да имат множествено `Note` обекти за контекст
- `format_with_source()` генерира красиво форматиране с source code
- Error codes са категоризирани по диапазони за лесно разпознаване

