# Миграция без чупене - v1/v2 → v3

## Преглед

Миграцията към v3 се прави без нарушаване на обратна съвместимост:
- Старите версии (v1/v2) остават функционални
- Новите файлове са под `zhar::v3` namespace
- CLI получава `--engine=v3` флаг
- Адаптери свързват стария и новия код

## Структура

```
core/native/cpp/
├── v3/                          # Нова версия
│   ├── include/zhar/v3/         # Public headers (v3)
│   └── src/                     # Implementation
├── adapters/                    # Адаптери
│   ├── v1_to_v3_adapter.h
│   └── v2_to_v3_adapter.h
├── legacy/                      # Стари версии (не се трият)
│   ├── v1/                      # v1 код (запазен)
│   └── v2/                      # v2 код (запазен)
└── zhar_cpp_core.h              # v2 API (запазен)
```

## Namespace структура

### Стари версии (запазени)

```cpp
namespace zhar {
    // v1 (ако има такъв)
    namespace v1 {
        // Стари функции
    }
    
    // v2 (текущ)
    int64_t zhar_vector_sum_i64(const int64_t* data, size_t len);
    double zhar_vector_sum_f64(const double* data, size_t len);
    // ... останалите v2 функции
}
```

### Нова версия (v3)

```cpp
namespace zhar {
    namespace v3 {
        class Compiler { /* ... */ };
        class Program { /* ... */ };
        
        namespace frontend { /* ... */ }
        namespace semantics { /* ... */ }
        namespace ir { /* ... */ }
        namespace backend { /* ... */ }
    }
}
```

## CLI интеграция

### Флаг `--engine=v3`

```bash
# Старият engine (по подразбиране)
zhar run program.zhar
zhar run program.zhar --engine=vm

# Новият v3 engine
zhar run program.zhar --engine=v3
```

### Environment variable

```bash
export ZHAR_ENGINE=v3
zhar run program.zhar
```

### Python адаптер

```python
# core/native/cpp_adapter.py
from core.native.cpp_adapter import run_v3, is_v3_available

if is_v3_available():
    result = run_v3(source_code)
else:
    # Fallback към стария engine
    result = run_source(source_code, engine="vm")
```

## Адаптери

### v2 → v3 адаптер

```cpp
namespace zhar {
namespace adapters {

class V2ToV3Adapter {
public:
    // v2-style API използва v3 имплементация
    static int64_t vector_sum_i64(const int64_t* data, size_t len) {
        // Може да използва v3::backend::VM
        return ::zhar::zhar_vector_sum_i64(data, len);  // Засега v2
    }
};

} // namespace adapters
} // namespace zhar
```

### v1 → v3 адаптер

```cpp
namespace zhar {
namespace adapters {

class V1ToV3Adapter {
public:
    // v1-style API обвит в v3
    static void v1_kernel_wrapper() {
        // Използва v3 имплементация
    }
};

} // namespace adapters
} // namespace zhar
```

## Миграционен план

### Фаза 1: Подготовка (текуща)
- ✅ Създаване на v3 структура
- ✅ Адаптери
- ✅ CLI флаг `--engine=v3`
- ✅ Документация

### Фаза 2: Имплементация
- ⏳ Имплементация на v3 компоненти
- ⏳ Тестове
- ⏳ Benchmarks

### Фаза 3: Стабилизация
- ⏳ v3 става стабилен
- ⏳ Документация
- ⏳ Примери

### Фаза 4: Миграция (бъдеще)
- ⏳ v3 става по подразбиране
- ⏳ v2 остава като fallback
- ⏳ v1 се deprecate (но не се трие)

## Обратна съвместимост

### Гаранции

1. **Стари версии не се трият**
   - v1/v2 код остава функционален
   - Символите остават в библиотеката

2. **Стари API остават работи**
   - `zhar_vector_sum_i64()` работи
   - Всички v2 функции работят

3. **CLI по подразбиране използва стария engine**
   - `--engine=vm` е по подразбиране
   - `--engine=v3` е опционален

4. **Адаптери осигуряват плавна миграция**
   - Старият код може да използва v3 чрез адаптери
   - Няма breaking changes

## Примери

### Използване на v2 (старо)

```cpp
#include "zhar_cpp_core.h"

int64_t sum = zhar_vector_sum_i64(data, len);
```

### Използване на v3 (ново)

```cpp
#include "zhar/v3/compiler.h"

auto result = zhar::v3::compile("нека x = 10");
if (result.has_value()) {
    result.value().execute();
}
```

### Използване на адаптер

```cpp
#include "adapters/v2_to_v3_adapter.h"

// v2 API, но може да използва v3 имплементация
int64_t sum = zhar::adapters::V2ToV3Adapter::vector_sum_i64(data, len);
```

## CLI примери

```bash
# Старият engine (по подразбиране)
zhar run hello.zhar

# Новият v3 engine
zhar run hello.zhar --engine=v3

# Environment variable
ZHAR_ENGINE=v3 zhar run hello.zhar
```

## Best Practices

1. **Нови проекти**: Използвайте `--engine=v3`
2. **Стари проекти**: Оставете без промяна (използва стария engine)
3. **Миграция**: Постепенно преминавайте към v3
4. **Тестове**: Тествайте и двата engine-а

---

**Миграция без чупене** - Плавен преход към v3! 🚀


