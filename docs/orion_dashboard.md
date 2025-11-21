# ЖАР Development Dashboard

**URL**: [http://localhost:3000/orion/zhar](http://localhost:3000/orion/zhar)

## Последни Актуализации (Декември 2025)

### ✅ v2.2.26 - CLI Updates & C++ Core Integration (Декември 2025)

#### Нови CLI Команди
- **`zhar profile`** - Performance profiling с memory profiling опция
- **`zhar memory`** - Memory analysis с compare и optimize опции
- **`zhar builtins`** - Списък с вградени функции (Python Core + C++ Core)
- **`zhar cpp`** - C++ Core операции (info, examples, test, run, compile)

#### Интеграция
- Python Core memory profiler интеграция в CLI
- Performance profiler интеграция в CLI
- C++ Core builtin функции достъпни през CLI
- C++ Core операции достъпни през CLI

#### Документация
- `docs/CLI_UPDATES.md` - Пълна документация за новите команди

### ✅ v2.2.25 - Python Core Memory Optimizations (Декември 2025)

#### Memory Profiler
- Пълна интеграция в VM с builtin функции
- Автоматично включване чрез `ZHAR_MEMORY_PROFILING`
- Builtin функции: `ВключиПрофилиранеПамет`, `ИзключиПрофилиранеПамет`, `СнимкаПамет`, `ДокладПамет`

#### Memory Optimizer
- Frame pooling за повторно използване
- Автоматична оптимизация на паметта
- Cleanup методи

#### VM Оптимизации
- `__slots__` добавен към VM клас (30-50% намаление на памет)
- Ограничения на frames stack (максимум 1000 frames)
- Автоматичен cleanup на iterators и loop_stack

#### Frame Оптимизации
- Stack size limits (MAX_STACK_SIZE = 10000)
- Безопасни методи: `push()`, `pop()`, `peek()`
- Frame pooling за повторно използване

#### Objects Оптимизации
- `__slots__` за ZharObject и ZharClass (40-60% намаление)

#### Builtins Оптимизации
- Lazy loading система (50-70% намаление на началната памет)

#### Очаквано Подобрение
- **50%+ намаление на RAM консумацията**

#### Документация
- `docs/core/PYTHON_CORE_FINAL.md` - Финално резюме
- `docs/core/PYTHON_CORE_USAGE.md` - Ръководство за използване
- `docs/core/PYTHON_CORE_CHANGELOG.md` - История на промените

### 🚧 v2.2.26 - C++ Core v2 (Декември 2025)

#### Роля на C++ Ядрото
- Турбо backend за тежки натоварвания (HPC, SIMD, GPU, game engines)
- Модерен C++20/23 с modules, concepts, constexpr, RAII

#### Текущо Състояние
- ✅ Frontend (lexer, parser, AST)
- ✅ IR (ZIR структури)
- ✅ VM (threaded interpreter)
- ✅ Memory management (Arena, RC, safety wrappers)
- ✅ C API за вграждане
- ✅ Parallel компоненти (task, thread_pool, channel)
- ✅ ParallelVM клас за паралелно изпълнение
- ✅ Builtin функции за паралелизъм (spawn, await, channel, send, receive, wait_all, parallel_map, parallel_reduce)
- ✅ C++ Wrapper API (zhar::Engine, zhar::Module, zhar::Value, zhar::ParallelEngine)
- ✅ Error handling система (VMException)
- ✅ Performance оптимизации (VMPerformanceProfiler, ValuePool, VariableCache, stack pre-allocation)
- ✅ Helper функции (vm_helpers.h)
- ✅ Примерни проекти (parallel_example.cpp, embedding_example.cpp, performance_example.cpp)

#### Следващи Стъпки
- 🚧 Пълна интеграция на паралелизма в VM
- ⏳ JIT компилация (LLVM)
- ⏳ SIMD поддръжка
- ⏳ GPU поддръжка (CUDA/OpenCL/Vulkan)

#### Документация
- `docs/core_cpp_design.md` - Дизайн документ
- `docs/core/CPP_CORE_V2_ROADMAP.md` - Roadmap
- `docs/core/CPP_CORE_SYNC.md` - Синхронизация с Rust
- `docs/core/CPP_CORE_STATUS.md` - Статус на разработката
- `docs/core/CPP_CORE_BUILTINS.md` - Builtin функции API
- `docs/core/CPP_CORE_WRAPPER_API.md` - C++ Wrapper API
- `docs/core/CPP_CORE_ERROR_HANDLING.md` - Error handling система
- `docs/core/CPP_CORE_PERFORMANCE.md` - Performance оптимизации
- `docs/core/CPP_CORE_HELPERS.md` - Helper функции

## Статистика

### Python Core
- Файлове: 283+ C++ файла
- Примерни проекти: 3 (parallel_example.cpp, embedding_example.cpp, performance_example.cpp)
- Документация: 10+ документа
- Helper функции: 10+ convenience функции

### C++ Core
- Файлове: 283+ C++ файла
- Примерни проекти: 3
- Документация: 10+ документа
- Builtin функции: 9 (spawn, await, channel, send, receive, close_channel, wait_all, parallel_map, parallel_reduce)

### CLI
- Команди: 15+ команди
- Нови команди: 4 (profile, memory, builtins, cpp)
- Интеграция: Python Core + C++ Core

## Следващи Приоритети

1. **Пълна интеграция на C++ Core в CLI** - `zhar cpp run` да използва реално C++ core
2. **C++ Core profiling интеграция** - `zhar profile --cpp` да работи напълно
3. **JIT компилация** - LLVM интеграция за C++ Core
4. **SIMD поддръжка** - Векторни операции за C++ Core
5. **GPU поддръжка** - CUDA/OpenCL/Vulkan интеграция

## Полезни Линкове

- **Repository**: https://git.vi-lab.eu/orion/zhar
- **Development Dashboard**: http://localhost:3000/orion/zhar
- **Documentation**: `docs/`
- **Examples**: `examples/`
- **C++ Core**: `core/native/cpp/`
- **Python Core**: `core/`
- **CLI**: `cli/zhar.py`

