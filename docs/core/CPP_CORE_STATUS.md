# ЖАР C++ Core - Статус на Разработката

## Общ Статус

**Версия:** 2.2.26  
**Дата:** Декември 2025  
**Статус:** 🟡 В разработка

## Завършени Етапи

### ✅ Етап 0 – Цели и Граници
- [x] Дизайн документ (`docs/core_cpp_design.md`)
- [x] Описание на ролята на C++ ядрото
- [x] Минимален набор от функционалности
- [x] Граници (какво няма да прави)
- [x] Синхронизация с Rust ядро (`docs/core/CPP_CORE_SYNC.md`)

### ✅ Етап 1 – Скелет на Проекта
- [x] Структура `core/native/cpp/`
- [x] `CMakeLists.txt` с C++20/23
- [x] Базов C API (`c_abi_vm.h`, `c_abi_vm.cpp`)
- [x] CI интеграция (готово за добавяне)

### ✅ Етап 4 – Паралелизъм
- [x] `ParallelVM` клас
- [x] `ThreadPool` имплементация
- [x] `Task` и `Channel` абстракции
- [x] API за задачи на ниво ЖАР (builtin функции)
- [x] BuiltinRegistry система
- [x] Интеграция в VM (handle_call)
- [x] Тестови примери (`examples/parallel_example.cpp`)

### ✅ Етап 5 – FFI и Embedding
- [x] Стабилизиран C API
- [x] C++ wrapper класове (`zhar::Engine`, `zhar::Module`, `zhar::Value`)
- [x] `ParallelEngine` клас
- [x] Документация (`docs/core/CPP_CORE_WRAPPER_API.md`)
- [x] Примерни проекти за embedding (`examples/embedding_example.cpp`, `examples/parallel_example.cpp`)

## В Процес

### ✅ Етап 2 – Минимална VM и IR (Частично)
- [x] ZIR/IR структури
- [x] Базов интерпретатор
- [x] CALL опкод обработка (за builtin функции)
- [x] CALL опкод генериране в ZIR generator
- [ ] Пълна поддръжка на ЖАР функции (дефинирани от потребителя)
- [ ] Function definitions в ZIR

### ✅ Етап 3 – Памет и Ресурси (Частично)
- [x] `Arena` allocator
- [x] Safety wrappers (`Span`, `NonNull`)
- [x] RC/ownership схема (основна имплементация)
- [x] Debug режим с проверки (`VM::set_debug_mode()`)

## Следващи Стъпки

1. **Пълна имплементация на builtin функции** - spawn, await, channels (изисква поддръжка на функции в ZIR)
2. **Поддръжка на ЖАР функции** - function definitions и извиквания
3. **Поддръжка на масиви** - за parallel_map/reduce
4. **Примерни проекти** - embedding в C++ приложения
5. **Допълнителни тестове** - интеграционни тестове за builtin функции от ЖАР код

## Технически Детайли

### Архитектура
- **IR Format**: ZIR (ЖАР Intermediate Representation)
- **VM Type**: Stack-based interpreter
- **Threading**: ThreadPool с priority queue
- **Memory**: Arena allocator + safety wrappers
- **Builtin System**: BuiltinRegistry с native функции

### Build System
- **CMake**: C++20 standard
- **Dependencies**: OpenMP (optional), ICU4C (optional), utfcpp (optional)
- **Output**: Shared library `libzhar_cpp_core.so`

### Файлове
- `core/native/cpp/backend/vm/vm.h` - Базов VM
- `core/native/cpp/backend/vm/vm_parallel.h` - ParallelVM
- `core/native/cpp/backend/vm/vm_builtins.h` - Builtin функции
- `core/native/cpp/backend/vm/vm_utils.h` - Utility функции
- `core/native/cpp/backend/vm/vm_error.h` - Error handling
- `core/native/cpp/backend/vm/vm_perf.h` - Performance оптимизации
- `core/native/cpp/backend/vm/vm_helpers.h` - Helper функции
- `core/native/cpp/parallel/thread_pool.h` - ThreadPool
- `core/native/cpp/parallel/channel.h` - Channel
- `core/native/cpp/ffi/c_abi_vm.h` - C API
- `core/native/cpp/ffi/cpp_wrapper.h` - C++ Wrapper API

### Builtin Функции
- `spawn()` - създаване на паралелни задачи
- `await()` - изчакване на задача
- `channel()` - създаване на канали
- `send()` / `receive()` - комуникация през канали
- `wait_all()` - изчакване на всички задачи
- `parallel_map()` / `parallel_reduce()` - паралелни операции

## Документация

- `docs/core/CPP_CORE_BUILTINS.md` - Builtin функции API
- `docs/core/CPP_CORE_WRAPPER_API.md` - C++ Wrapper API
- `docs/core/CPP_CORE_CALL_IMPLEMENTATION.md` - CALL опкод имплементация
- `docs/core/CPP_CORE_COMPLETION.md` - Завършени TODO задачи
- `docs/core/CPP_CORE_UTILITIES.md` - Utility функции
- `docs/core/CPP_CORE_ERROR_HANDLING.md` - Error handling система
- `docs/core/CPP_CORE_PERFORMANCE.md` - Performance оптимизации
- `docs/core/CPP_CORE_HELPERS.md` - Helper функции
- `docs/core/CPP_CORE_V2_ROADMAP.md` - Roadmap
- `docs/core/CPP_CORE_SYNC.md` - Синхронизация с Rust

## Бележки

- C++ ядрото е в активна разработка
- CALL опкодът е имплементиран и работи за builtin функции
- Builtin функциите могат да се извикват от ЖАР код чрез CALL опкода
- C++ Wrapper API е готов за използване
- Паралелното изпълнение е функционално на ниво C++
- Debug режимът е наличен за development и debugging
- Примерни проекти са създадени за демонстрация на embedding
- Utility функции са добавени за по-лесна работа с Value типове
- Интеграционни тестове са създадени за builtin функции
- Всички TODO коментари са документирани с ясна информация
- ЖАР функциите (дефинирани от потребителя) все още не са поддържани - изисква function definitions в ZIR
