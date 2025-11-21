# ЖАР C++ Core - C++ Wrapper API

## Обзор

C++ Wrapper API предоставя модерен, типобезопасен интерфейс за embedding на ЖАР в C++ приложения.

## Основни Класове

### `zhar::Value`

Типобезопасна обвивка около VM Value.

```cpp
#include "ffi/cpp_wrapper.h"

using namespace zhar;

// Create values
Value num(42.0);
Value str("Hello");
Value flag(true);
Value null_val;  // Null value

// Type queries
if (num.is_number()) {
    double n = num.as_number();
}

if (str.is_string()) {
    std::string s = str.as_string();
}

// String representation
std::cout << num.to_string() << std::endl;
```

### `zhar::Module`

Компилиран ЖАР модул, който може да се изпълнява многократно.

```cpp
// Compile source code
auto module_result = Module::compile("печат(42)");
if (!module_result.has_value()) {
    std::cerr << "Compilation error: " << module_result.error() << std::endl;
    return;
}

Module module = module_result.value();

// Execute module
auto result = module.execute();
if (result.has_value()) {
    std::cout << "Result: " << result->to_string() << std::endl;
}

// Execute with custom VM
backend::VM custom_vm;
auto result2 = module.execute_with(custom_vm);
```

### `zhar::Engine`

Основен интерфейс за изпълнение на ЖАР код.

```cpp
// Create engine
Engine engine;

// Evaluate code
auto result = engine.eval("печат(42)");
if (result.has_value()) {
    std::cout << "Result: " << result->to_string() << std::endl;
} else {
    std::cerr << "Error: " << result.error() << std::endl;
}

// Set/get global variables
engine.set_global("x", Value(100.0));
auto x_value = engine.get_global("x");
if (x_value.has_value()) {
    std::cout << "x = " << x_value->as_number() << std::endl;
}

// Access underlying VM (for advanced usage)
backend::VM& vm = engine.vm();
```

### `zhar::ParallelEngine`

Engine с поддръжка за паралелно изпълнение.

```cpp
// Create parallel engine with custom number of workers
ParallelEngine engine(4);  // 4 worker threads

// Use like regular Engine
auto result = engine.eval("печат(42)");

// Wait for all parallel tasks
engine.wait_all_tasks();

// Get thread pool statistics
auto stats = engine.get_stats();
std::cout << "Active workers: " << stats.active_workers << std::endl;
std::cout << "Pending tasks: " << stats.pending_tasks << std::endl;
std::cout << "Completed tasks: " << stats.completed_tasks << std::endl;

// Access ParallelVM
backend::ParallelVM& parallel_vm = engine.parallel_vm();
```

## Примери

### Пример 1: Основно използване

```cpp
#include "ffi/cpp_wrapper.h"
#include <iostream>

int main() {
    using namespace zhar;
    
    Engine engine;
    
    // Evaluate simple expression
    auto result = engine.eval("42 + 10");
    if (result.has_value()) {
        std::cout << "Result: " << result->as_number() << std::endl;
    }
    
    return 0;
}
```

### Пример 2: Глобални променливи

```cpp
Engine engine;

// Set global variable
engine.set_global("x", Value(100.0));
engine.set_global("y", Value(200.0));

// Use in code
auto result = engine.eval("x + y");
if (result.has_value()) {
    std::cout << "x + y = " << result->as_number() << std::endl;
}

// Get global variable
auto x = engine.get_global("x");
if (x.has_value()) {
    std::cout << "x = " << x->as_number() << std::endl;
}
```

### Пример 3: Модули

```cpp
// Compile once
auto module_result = Module::compile(R"(
    нека x = 10
    нека y = 20
    печат(x + y)
)");

if (!module_result.has_value()) {
    std::cerr << "Compilation failed: " << module_result.error() << std::endl;
    return 1;
}

Module module = module_result.value();

// Execute multiple times
for (int i = 0; i < 10; ++i) {
    auto result = module.execute();
    // ...
}
```

### Пример 4: Паралелно изпълнение

```cpp
ParallelEngine engine(4);

// Execute multiple tasks
for (int i = 0; i < 100; ++i) {
    engine.eval("печат(" + std::to_string(i) + ")");
}

// Wait for all tasks to complete
engine.wait_all_tasks();

// Check statistics
auto stats = engine.get_stats();
std::cout << "Completed " << stats.completed_tasks << " tasks" << std::endl;
```

## Error Handling

API-то използва `std::expected` за типобезопасна обработка на грешки:

```cpp
auto result = engine.eval("невалиден код");
if (!result.has_value()) {
    std::cerr << "Error: " << result.error() << std::endl;
    // Handle error
} else {
    // Use result
    Value value = result.value();
}
```

## Преимущества

1. **Типобезопасност**: Използва C++ типове вместо сурови указатели
2. **RAII**: Автоматично управление на ресурсите
3. **Модерен C++**: Използва `std::expected`, move semantics, и др.
4. **Лесно използване**: Интуитивен API
5. **Разширяемост**: Лесно добавяне на нови функции

## Сравнение с C API

| Feature | C API | C++ Wrapper |
|---------|-------|-------------|
| Типобезопасност | ❌ | ✅ |
| RAII | ❌ | ✅ |
| Error handling | Return codes | std::expected |
| Memory management | Manual | Automatic |
| Modern C++ | ❌ | ✅ |

## Статус

**Завършено:**
- ✅ Value wrapper
- ✅ Module class
- ✅ Engine class
- ✅ ParallelEngine class
- ✅ Error handling с std::expected
- ✅ Global variable management

**Следващи стъпки:**
- 🔄 Поддръжка на функции
- 🔄 Поддръжка на масиви и речници
- 🔄 Serialization/deserialization на модули
- 🔄 JIT compilation hooks

