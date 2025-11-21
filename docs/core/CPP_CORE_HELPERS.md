# ЖАР C++ Core - Helper Functions

## Обзор

`vm_helpers.h` предоставя convenience функции за по-лесна работа с VM.

## Helper Функции

### VM Creation

```cpp
#include "backend/vm/vm_helpers.h"

using namespace zhar::backend::vm_helpers;

// Create VM with default configuration
auto vm = create_vm();  // debug_mode=false, profiling=false

// Create VM with debug mode
auto vm_debug = create_vm(true, false);

// Create VM with profiling
auto vm_profiling = create_vm(false, true);

// Create ParallelVM
auto parallel_vm = create_parallel_vm(4, false, true);
```

### Variable Management

```cpp
// Set multiple variables at once
std::vector<std::pair<std::string, Value>> vars = {
    {"x", Value(10.0)},
    {"y", Value(20.0)},
    {"z", Value(30.0)}
};
set_variables(vm, vars);

// Get multiple variables at once
std::vector<std::string> names = {"x", "y", "z"};
auto values = get_variables(vm, names);
for (const auto& [name, value] : values) {
    std::cout << name << " = " << value.as_number() << std::endl;
}
```

### Code Execution

```cpp
// Execute code string (requires compiler integration)
auto result = eval_string(vm, "x + y");
if (result.has_value()) {
    std::cout << "Result: " << result->as_number() << std::endl;
} else {
    std::cerr << "Error: " << result.error() << std::endl;
}

// Execute with ParallelVM
auto result2 = eval_string_parallel(parallel_vm, "x + y");
```

### Performance Profiling

```cpp
// Execute with performance profiling
auto [result, stats] = eval_with_profiling(vm, "x + y");
std::cout << "Instructions: " << stats.instructions_executed << std::endl;
std::cout << "Execution time: " << stats.execution_time.count() << " ms" << std::endl;
```

### Batch Execution

```cpp
// Execute multiple code strings
std::vector<std::string> code_strings = {
    "x + y",
    "x * y",
    "x - y"
};
auto results = batch_eval(vm, code_strings);
for (const auto& result : results) {
    if (result.has_value()) {
        std::cout << "Result: " << result->as_number() << std::endl;
    }
}
```

### Context Execution

```cpp
// Execute code with variable context
std::vector<std::pair<std::string, Value>> context = {
    {"x", Value(10.0)},
    {"y", Value(20.0)}
};
auto result = eval_with_context(vm, "x + y", context);
// Context variables are automatically restored after execution
```

### Error Handling

```cpp
// Execute with custom error handler
eval_with_handler(vm, "x + y", [](const VMException& e) {
    std::cerr << "VM Error: " << e.full_message() << std::endl;
});
```

## Предимства

1. **Convenience**: По-лесен API за често използвани операции
2. **Consistency**: Единен начин за работа с VM
3. **Error Handling**: Вградена error handling
4. **Performance**: Оптимизации вградени в helper функциите

## Използване

Helper функциите са header-only и се включват автоматично:

```cpp
#include "backend/vm/vm_helpers.h"
```

Всички функции са в `vm_helpers` namespace за ясно разделение.

