# Синхронизация на пътищата на библиотеките

**Дата:** 2025-11-24

## Поправени проблеми

### 1. C++ Include пътища

**Проблем:** `cpp_wrapper.cpp` и `test_builtin_integration.cpp` използваха неправилен include път:
```cpp
#include "../../frontend/lexer/lexer.h"  // ❌ Файлът не съществува
```

**Решение:** Поправено на:
```cpp
#include "../frontend/lexer/token.h"  // ✅ Lexer класът е дефиниран в token.h
```

**Файлове:**
- `core/native/cpp/ffi/cpp_wrapper.cpp`
- `core/native/cpp/tests/integration/test_builtin_integration.cpp`

### 2. Дублирана функция в C++ v3

**Проблем:** `compile_to_zir` беше дефинирана два пъти:
- В `v3/include/zhar/v3/compiler.h` като inline функция
- В `v3/src/zir_bridge.cpp` като имплементация

**Решение:** Премахната имплементацията от `zir_bridge.cpp`, тъй като функцията вече е inline в header файла.

**Файл:**
- `core/native/cpp/v3/src/zir_bridge.cpp`

## Текущо състояние на библиотеките

### Go Core
- **Файл:** `core/native/go/libzhar_go_kernels.so`
- **Размер:** 1.5M
- **Дата:** Nov 24 11:18
- **Статус:** ✅ Компилирана и готова

### C++ Core
- **Файл:** `core/native/cpp/build/libzhar_cpp_core.so`
- **Дата:** Nov 20 09:32
- **Статус:** ⚠️ Трябва recompile след поправките

### Rust Core
- **Статус:** ❌ Не е компилиран (PyO3 0.22.6 не поддържа Python 3.14)

## Environment променливи

### LD_LIBRARY_PATH
- **Текущо:** Не е зададено
- **Препоръка:** Добави пътищата към `.so` файловете при нужда:
  ```bash
  export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/home/ghost/zhar/core/native/go:/home/ghost/zhar/core/native/cpp/build
  ```

### PYTHONPATH
- **Текущо:** Не е зададено
- **Препоръка:** Python автоматично намира модули в `sys.path`

### GOPATH
- **Текущо:** `/home/ghost/go`
- **Статус:** ✅ Правилно зададено

## Следващи стъпки

1. **Recompile C++ Core:**
   ```bash
   cd core/native/cpp
   ./build.sh Release
   ```

2. **Проверка на зависимости:**
   - Всички `.so` файлове имат правилни зависимости (проверено с `ldd`)

3. **Rust Core:**
   - Изчакай актуализация на PyO3 за Python 3.14 поддръжка
   - Или използвай `PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1` за ABI3 build

## Проверка на синхронизация

Всички include пътища са проверени и синхронизирани:
- ✅ `cpp_wrapper.cpp` използва правилния път
- ✅ `test_builtin_integration.cpp` използва правилния път
- ✅ Другите файлове използват `token.h` правилно
- ✅ Няма дублирани дефиниции на функции

