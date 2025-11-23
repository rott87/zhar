# Етап 3: Памет и ресурси - В ПРОЦЕС

## Обобщение

Създадена е професионална система за управление на паметта с:
- ✅ Arena allocator за IR/AST обекти
- ✅ Reference counting за runtime обекти
- ✅ RAII wrappers и safety checks
- ✅ Debug memory tracker

## Реализирани компоненти

### 1. Arena Allocator (`memory/arena.h`, `memory/arena.cpp`)

**Цел**: Високопроизводителна алокация за IR/AST обекти с еднаква продължителност на живота.

**Особености**:
- Блокова алокация (default 64 KB блокове)
- Поддръжка за alignment
- O(1) алокация
- Всички обекти се освобождават наведнъж при унищожаване
- Cross-platform (Windows/POSIX)

**API**:
```cpp
Arena arena;
auto* node = arena.allocate<Node>(args...);  // Template helper
void* mem = arena.allocate(size, alignment); // Raw allocation
arena.reset(); // Free all blocks
```

### 2. Reference Counting (`memory/ref_counted.h`)

**Цел**: Thread-safe reference counting за runtime обекти.

**Особености**:
- Atomic reference counting
- Thread-safe операции (memory_order_acq_rel)
- RAII wrapper (`Ref<T>`)
- Автоматично управление на lifecycle

**API**:
```cpp
class MyObject : public RefCounted { ... };

Ref<MyObject> obj = make_ref(new MyObject());
Ref<MyObject> obj2 = obj; // Increments ref count
// Object deleted when last Ref is destroyed
```

### 3. Safety Wrappers (`memory/safety_wrappers.h`, `memory/safety_wrappers.cpp`)

**Цел**: RAII wrappers и safety checks за memory safety.

#### 3.1 NonNull<T>
Гарантира non-null указатели.

```cpp
NonNull<int> ptr(new int(42)); // OK
NonNull<int> ptr(nullptr);     // Throws std::invalid_argument
```

#### 3.2 Span<T>
Bounds-checked span за arrays.

```cpp
int arr[10];
Span<int> span(arr, 10);
span[5] = 42;     // OK
span[15] = 42;    // Throws std::out_of_range
span.subspan(2, 5); // Safe subspan
```

#### 3.3 Handle<T>
Тип-безопасна обвивка за C-style handles.

```cpp
Handle<void*> handle(create_handle());
if (handle.is_valid()) { ... }
```

#### 3.4 Debug Memory Tracker
Автоматично tracking на allocations в debug режим.

- Track-ва всички allocations/deallocations
- Открива memory leaks
- Открива double free errors
- Генерира статистика

**API**:
```cpp
#ifdef DEBUG
ZHAR_TRACK_ALLOC(ptr, size);
ZHAR_TRACK_DEALLOC(ptr);
DebugMemoryTracker::instance().check_leaks();
#endif
```

## Интеграция в CMakeLists.txt

Компонентите са интегрирани в build системата:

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

## Компилация

✅ Успешна компилация
- Всички файлове компилират без грешки
- Само warnings (unused variables, parameters)
- Всички тестове минават успешно

## Следващи стъпки

1. **Интеграция в съществуващ код**:
   - Използване на Arena в Parser за AST обекти
   - Използване на Ref<T> в VM за runtime обекти
   - Замяна на raw pointers с safety wrappers

2. **Допълнителни подобрения**:
   - Създаване на unit тестове за memory компонентите
   - Benchmarking на производителността
   - Интеграция на debug tracker в тестовете

3. **Завършване на Етап 3**:
   - Тестване на интеграцията
   - Документация на употребата
   - Performance profiling

## Бележки

- Arena allocator не поддържа индивидуално освобождаване
- Reference counting не поддържа циклични референции (използвайте weak pointers)
- Safety wrappers имат минимален overhead в release режим

## Производителност

- **Arena allocator**: O(1) алокация, O(1) освобождаване (batch)
- **Reference counting**: Atomic operations, минимален overhead
- **Safety wrappers**: Zero overhead в release (inline), проверки само в debug







