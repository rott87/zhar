# Миграция без чупене - Резюме

## ✅ Създадена структура

### 1. v3 Namespace и директории

**Създадени:**
- `v3/include/zhar/v3/` - Public headers за v3
- `v3/src/` - Implementation (за бъдеща имплементация)
- `v3/README.md` - Документация

**Namespace:**
```cpp
namespace zhar {
    namespace v3 {
        // Нови компоненти
    }
}
```

### 2. Адаптери

**Създадени:**
- `adapters/v2_to_v3_adapter.h` - Адаптер v2 → v3
- `adapters/v1_to_v3_adapter.h` - Адаптер v1 → v3

**Цел:** Позволяват на стария код да използва v3 функционалност

### 3. Legacy директория

**Създадена:**
- `legacy/README.md` - Документация за стари версии

**Гаранция:** Стари версии **не се трият**

### 4. CLI интеграция

**Обновен:** `cli/zhar.py`

**Промени:**
- Добавен `--engine=v3` флаг
- Fallback към стария engine ако v3 не е наличен
- Environment variable `ZHAR_ENGINE=v3`

**Използване:**
```bash
# Старият engine (по подразбиране)
zhar run program.zhar

# Новият v3 engine
zhar run program.zhar --engine=v3
```

### 5. Python адаптер

**Създаден:** `core/native/cpp_adapter.py`

**Функционалност:**
- `is_v3_available()` - Проверка за наличност
- `run_v3()` - Изпълнение чрез v3
- `compile_v3()` - Компилация до ZIR

**Fallback:** Автоматичен fallback към стария engine

## 📋 Гаранции за обратна съвместимост

### ✅ Стари версии не се трият
- v1/v2 код остава функционален
- Символите остават в библиотеката
- API-тата остават работи

### ✅ CLI по подразбиране използва стария engine
- `--engine=vm` е по подразбиране
- `--engine=v3` е опционален
- Fallback автоматично

### ✅ Адаптери осигуряват плавна миграция
- Старият код може да използва v3
- Няма breaking changes
- Постепенна миграция

## 🚀 Миграционен план

### Фаза 1: Подготовка ✅
- ✅ v3 структура
- ✅ Адаптери
- ✅ CLI флаг
- ✅ Документация

### Фаза 2: Имплементация ⏳
- ⏳ v3 компоненти
- ⏳ Тестове
- ⏳ Benchmarks

### Фаза 3: Стабилизация ⏳
- ⏳ v3 става стабилен
- ⏳ Документация
- ⏳ Примери

### Фаза 4: Миграция (бъдеще) ⏳
- ⏳ v3 става по подразбиране
- ⏳ v2 остава като fallback
- ⏳ v1 се deprecate (но не се трие)

## 📝 Примери

### CLI

```bash
# Старият engine
zhar run hello.zhar

# Новият v3 engine
zhar run hello.zhar --engine=v3

# Environment variable
ZHAR_ENGINE=v3 zhar run hello.zhar
```

### C++

```cpp
// Старият v2 API (работи)
int64_t sum = zhar_vector_sum_i64(data, len);

// Новият v3 API
auto result = zhar::v3::compile("нека x = 10");
if (result.has_value()) {
    result.value().execute();
}

// Адаптер
int64_t sum = zhar::adapters::V2ToV3Adapter::vector_sum_i64(data, len);
```

### Python

```python
# CLI автоматично използва адаптера
# zhar run program.zhar --engine=v3

# Или програмно
from core.native.cpp_adapter import run_v3, is_v3_available

if is_v3_available():
    result = run_v3(source_code)
else:
    # Fallback
    result = run_source(source_code, engine="vm")
```

## 🎯 Best Practices

1. **Нови проекти**: Използвайте `--engine=v3`
2. **Стари проекти**: Оставете без промяна
3. **Миграция**: Постепенно преминавайте към v3
4. **Тестове**: Тествайте и двата engine-а

---

**Миграция без чупене** - Плавен преход към v3! 🚀


