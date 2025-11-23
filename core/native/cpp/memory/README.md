# ЖАР C++ Core - Memory Management

Професионална система за управление на паметта за ЖАР C++ ядрото.

## Компоненти

### 1. Arena Allocator (`arena.h`, `arena.cpp`)

Високопроизводителен arena allocator за IR/AST обекти.

**Особености:**
- Бърза алокация чрез блокове
- Всички обекти се освобождават наведнъж при унищожаване на arena
- Поддръжка за alignment
- Идеален за краткотрайни обекти с еднаква продължителност на живота

**Употреба:**
```cpp
#include "memory/arena.h"

using namespace zhar::memory;

// Create arena
Arena arena;

// Allocate object
auto* node = arena.allocate<ASTNode>(arg1, arg2);

// Or use template helper
auto* node = arena.allocate(sizeof(ASTNode), alignof(ASTNode));
new(node) ASTNode(arg1, arg2);

// All memory freed when arena is destroyed
```

### 2. Reference Counting (`ref_counted.h`)

Thread-safe reference counting за runtime обекти.

**Особености:**
- Atomic reference counting
- Thread-safe операции
- RAII wrapper (`Ref<T>`)
- Автоматично управление на lifecycle

**Употреба:**
```cpp
#include "memory/ref_counted.h"

using namespace zhar::memory;

// Base class for reference-counted objects
class MyObject : public RefCounted {
    // ...
};

// Use RAII wrapper
{
    Ref<MyObject> obj = make_ref(new MyObject());
    // Reference count is managed automatically
    Ref<MyObject> obj2 = obj; // Increments ref count
} // obj2 destroyed, ref count decremented
  // obj destroyed, ref count decremented
  // If ref count reaches 0, object is deleted
```

### 3. Safety Wrappers (`safety_wrappers.h`, `safety_wrappers.cpp`)

RAII wrappers и safety checks за memory safety.

**Компоненти:**

#### `NonNull<T>`
Гарантира, че указателят никога не е null.

```cpp
NonNull<int> ptr(new int(42)); // OK
NonNull<int> ptr(nullptr);     // Throws exception
```

#### `Span<T>`
Bounds-checked span за arrays.

```cpp
int arr[10];
Span<int> span(arr, 10);
span[5] = 42;     // OK
span[15] = 42;    // Throws std::out_of_range
```

#### `Handle<T>`
Тип-безопасна обвивка за C-style handles.

```cpp
Handle<void*> handle(create_handle());
if (handle) {
    // Handle is valid
}
```

#### Debug Memory Tracker
Автоматично tracking на allocations в debug режим.

```cpp
#ifdef DEBUG
    // Automatically tracks allocations/deallocations
    // Checks for leaks on program exit
#endif
```

## Интеграция

### CMake

Компонентите са автоматично включени в `CMakeLists.txt`:

```cmake
set(ZHAR_CORE_SOURCES
    # ...
    memory/arena.cpp
    memory/safety_wrappers.cpp
)

target_include_directories(zhar_cpp_core PUBLIC
    ${CMAKE_CURRENT_SOURCE_DIR}/memory
)
```

### Използване в кода

**Arena за AST/IR:**
```cpp
#include "memory/arena.h"

Arena ast_arena;
auto program = ast_arena.allocate<Program>();
// ... build AST using arena allocations
// All freed when ast_arena is destroyed
```

**Reference counting за runtime:**
```cpp
#include "memory/ref_counted.h"

class Value : public RefCounted {
    // ...
};

Ref<Value> value = make_ref(new Value());
// Automatic memory management
```

**Safety wrappers:**
```cpp
#include "memory/safety_wrappers.h"

NonNull<VM> vm(new VM());      // Guaranteed non-null
Span<uint8_t> code(code_ptr, size);  // Bounds-checked
Handle<VMHandle> handle(create_vm()); // Type-safe handle
```

## Debug режим

В debug режим (`-DDEBUG`), системата автоматично:
- Track-ва всички allocations
- Проверява за memory leaks
- Открива double free errors
- Генерира статистика за паметта

## Производителност

- **Arena allocator**: O(1) алокация, O(1) освобождаване (наведнъж)
- **Reference counting**: Atomic operations, минимален overhead
- **Safety wrappers**: Zero overhead в release режим (inline)

## Бележки

- Arena allocator не поддържа индивидуално освобождаване на обекти
- Reference counting не поддържа циклични референции (използвайте weak pointers)
- Safety wrappers включват runtime проверки (може да се деактивират в release)







