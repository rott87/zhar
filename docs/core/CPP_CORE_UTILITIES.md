# ЖАР C++ Core - Utility Functions

## Обзор

`vm_utils.h` предоставя helper функции за работа с VM и Value типове, които улесняват разработката и подобряват читаемостта на кода.

## Value Utilities

### Type Conversion

```cpp
#include "backend/vm/vm_utils.h"

using namespace zhar::backend::vm_utils;

// Convert to number (with type coercion)
Value num(42.0);
double n = to_number(num);  // 42.0

Value str("123");
double n2 = to_number(str);  // 123.0 (coerced)

// Convert to string
Value num2(42.0);
std::string s = to_string(num2);  // "42"

// Convert to boolean
Value num3(1.0);
bool b = to_boolean(num3);  // true
```

### Value Creation

```cpp
// Create values
Value num = from_number(42.0);
Value str = from_string("hello");
Value flag = from_boolean(true);
Value null = null_value();
```

### Type Checking

```cpp
Value val(42.0);

if (is_number(val)) {
    // Handle number
}

if (is_string(val)) {
    // Handle string
}

if (is_boolean(val)) {
    // Handle boolean
}

if (is_null(val)) {
    // Handle null
}
```

### Comparison

```cpp
Value a(42.0);
Value b(42.0);

if (equals(a, b)) {
    // Values are equal
}
```

### Debugging

```cpp
Value val(42.0);
std::string debug_str = value_to_string(val);
// Returns: "42.000000"

Value str_val("hello");
std::string debug_str2 = value_to_string(str_val);
// Returns: "\"hello\""

Value bool_val(true);
std::string debug_str3 = value_to_string(bool_val);
// Returns: "истина"
```

## Използване в Builtin Функции

Utility функциите са особено полезни в builtin функциите:

```cpp
Value my_builtin(VM& vm, const std::vector<Value>& args) {
    using namespace zhar::backend::vm_utils;
    
    if (args.size() < 1) {
        throw std::runtime_error("Missing argument");
    }
    
    // Type checking
    if (!is_number(args[0])) {
        throw std::runtime_error("Expected number");
    }
    
    // Type conversion
    double num = to_number(args[0]);
    
    // Create result
    return from_number(num * 2);
}
```

## Предимства

1. **Type Safety**: Ясни type checks и conversions
2. **Readability**: По-чист и по-лесен за четене код
3. **Consistency**: Единен начин за работа с Value типове
4. **Debugging**: Лесно форматиране за debugging

## Интеграция

Utility функциите са header-only и се включват автоматично:

```cpp
#include "backend/vm/vm_utils.h"
```

Всички функции са `inline`, така че няма overhead при използване.

