# ЖАР C++ Core - Error Handling

## Обзор

C++ ядрото използва стандартизирана система за error handling чрез `VMException` класа и helper функции.

## VMException Клас

`VMException` е специализиран exception клас за VM грешки:

```cpp
#include "backend/vm/vm_error.h"

class VMException : public std::runtime_error {
    VMErrorType error_type;  // Тип на грешката
    std::string context;     // Контекст (име на функция и т.н.)
    uint32_t line;           // Номер на ред (ако е наличен)
    uint32_t column;         // Номер на колона (ако е наличен)
};
```

## Error Типове

### VMErrorType Enum

- `RUNTIME_ERROR` - Обща runtime грешка
- `TYPE_ERROR` - Типова грешка
- `STACK_ERROR` - Stack underflow/overflow
- `VARIABLE_ERROR` - Променлива не е намерена
- `FUNCTION_ERROR` - Функция не е намерена
- `ARGUMENT_ERROR` - Невалидни аргументи
- `MEMORY_ERROR` - Memory грешка
- `PARALLEL_ERROR` - Паралелна изпълнение грешка

## Helper Функции

### vm_error Namespace

```cpp
using namespace zhar::backend::vm_error;

// Runtime error
throw runtime_error("Обща грешка", "контекст");

// Type error
throw type_error("Очакван number, получен string", "my_function");

// Stack error
throw stack_error("Stack underflow при CALL");

// Variable error
throw variable_error("my_var");

// Function error
throw function_error("my_function");

// Argument error
throw argument_error("Недостатъчно аргументи", "my_function");

// Memory error
throw memory_error("Out of memory");

// Parallel error
throw parallel_error("spawn() изисква ParallelVM");
```

## Използване

### В Builtin Функции

```cpp
Value my_builtin(VM& vm, const std::vector<Value>& args) {
    using namespace zhar::backend::vm_error;
    
    if (args.empty()) {
        throw argument_error("Недостатъчно аргументи", "my_builtin");
    }
    
    if (!args[0].is_number()) {
        throw type_error("Очакван number", "my_builtin");
    }
    
    // ...
}
```

### В VM Операции

```cpp
Value VM::pop() {
    if (stack.empty()) {
        if (debug_mode_) {
            throw vm_error::stack_error("Stack underflow");
        }
        return Value();
    }
    // ...
}
```

### Error Handling в C++ Code

```cpp
try {
    vm.execute(program);
} catch (const VMException& e) {
    std::cerr << "VM Error: " << e.full_message() << std::endl;
    std::cerr << "Type: " << static_cast<int>(e.error_type) << std::endl;
    std::cerr << "Context: " << e.context << std::endl;
} catch (const std::exception& e) {
    std::cerr << "Error: " << e.what() << std::endl;
}
```

## Предимства

1. **Типобезопасност**: Различни error типове за различни ситуации
2. **Контекст**: Допълнителна информация за грешката
3. **Debugging**: По-лесно debugging с line/column информация
4. **Consistency**: Единен начин за error handling

## Full Message Format

`full_message()` връща форматирано съобщение:

```
[ErrorType] context: message (line X, column Y)
```

Пример:
```
[ArgumentError] в spawn(): Недостатъчно аргументи (line 5, column 10)
```

## Интеграция с Debug Mode

В debug режим, error handling предоставя допълнителна информация:

```cpp
vm.set_debug_mode(true);
try {
    vm.execute(program);
} catch (const VMException& e) {
    // В debug режим, грешките съдържат повече детайли
    std::cerr << e.full_message() << std::endl;
}
```

