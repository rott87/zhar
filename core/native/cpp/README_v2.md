# ЖАР C++ Core v2

Модерен C++ core с C ABI интерфейс за безопасен FFI и високопроизводителни векторни операции.

## 🚀 Особенности

- **C ABI интерфейс** - безопасен FFI за всички езици
- **Векторни операции** - i64/f64 (sum, dot, add)
- **Оптимизации** - `-O3 -march=native -fPIC -fvisibility=hidden`
- **OpenMP поддръжка** - опционална паралелизация
- **GoogleTest тестове** - пълно покритие
- **Sanitizers** - ASan/UBSan/TSan опция
- **Python мост** - интеграция без промяна на ЖАР кода

## 📦 Структура

```
core/native/cpp/
├── CMakeLists.txt          # CMake build система
├── zhar_cpp_core.h         # C ABI header
├── zhar_cpp_core.cpp       # C++ имплементация
├── tests/
│   ├── test_vectors.cpp    # Тестове за векторни операции
│   └── test_version.cpp    # Тестове за version()
└── README_v2.md            # Тази документация
```

## 🛠️ Компилиране

### Основни опции

```bash
cd core/native/cpp
mkdir build && cd build

# Release build с оптимизации
cmake .. -DCMAKE_BUILD_TYPE=Release \
         -DZHAR_ENABLE_OPENMP=ON \
         -DZHAR_ENABLE_TESTS=ON

# Debug build с sanitizers
cmake .. -DCMAKE_BUILD_TYPE=Debug \
         -DZHAR_ENABLE_OPENMP=ON \
         -DZHAR_ENABLE_TESTS=ON \
         -DZHAR_ENABLE_SANITIZERS=ON

# Build
cmake --build . -j$(nproc)

# Тестове
ctest --output-on-failure -V
# или
./zhar_cpp_core_tests
```

### CMake опции

- `ZHAR_ENABLE_OPENMP` (ON/OFF) - OpenMP паралелизация
- `ZHAR_ENABLE_TESTS` (ON/OFF) - GoogleTest тестове
- `ZHAR_ENABLE_SANITIZERS` (ON/OFF) - ASan/UBSan/TSan (само Debug)

## 📚 API

### Version

```c
const char* zhar_version(void);
```

### Vector Sum

```c
int64_t zhar_vector_sum_i64(const int64_t* data, size_t len);
double zhar_vector_sum_f64(const double* data, size_t len);
```

### Vector Dot Product

```c
int64_t zhar_vector_dot_i64(const int64_t* a, const int64_t* b, size_t len);
double zhar_vector_dot_f64(const double* a, const double* b, size_t len);
```

### Vector Addition

```c
// In-place (резултат в a)
int zhar_vector_add_i64(int64_t* a, const int64_t* b, size_t len);
int zhar_vector_add_f64(double* a, const double* b, size_t len);

// Out-of-place (резултат в out)
int zhar_vector_add_i64_out(const int64_t* a, const int64_t* b, int64_t* out, size_t len);
int zhar_vector_add_f64_out(const double* a, const double* b, double* out, size_t len);
```

## 🐍 Python интеграция

Python мостът е в `core/bridges/cpp_bridge.py`:

```python
from core.bridges import cpp_bridge

# Проверка за наличност
if cpp_bridge.is_available():
    print(f"Version: {cpp_bridge.version()}")
    
    # Векторни операции
    result = cpp_bridge.vector_sum_i64([1, 2, 3, 4, 5])  # 15
    dot = cpp_bridge.vector_dot_f64([1.0, 2.0], [3.0, 4.0])  # 11.0
    sum_vec = cpp_bridge.vector_add_i64([1, 2], [10, 20])  # [11, 22]
```

## ⚡ Производителност

- **Автоматична паралелизация** - OpenMP за масиви > 10000 елемента
- **SIMD оптимизации** - `-march=native` за CPU-специфични инструкции
- **Cache-friendly** - последователен достъп до паметта
- **Branch-free** - където е възможно

## 🧪 Тестване

```bash
# Всички тестове
./zhar_cpp_core_tests

# С verbose output
./zhar_cpp_core_tests --gtest_color=yes

# Конкретен тест
./zhar_cpp_core_tests --gtest_filter=VectorSumI64Test.*
```

## 🔧 Debugging

### Sanitizers

```bash
cmake .. -DCMAKE_BUILD_TYPE=Debug -DZHAR_ENABLE_SANITIZERS=ON
cmake --build .
export ASAN_OPTIONS=detect_leaks=1
export UBSAN_OPTIONS=print_stacktrace=1
./zhar_cpp_core_tests
```

### Valgrind

```bash
valgrind --leak-check=full --show-leak-kinds=all ./zhar_cpp_core_tests
```

## 📦 Инсталация

```bash
cmake --install . --prefix /usr/local
# или
sudo make install
```

Библиотеката се инсталира като:
- `/usr/local/lib/libzhar_cpp_core.so` (Linux)
- `/usr/local/include/zhar_cpp_core.h`

## 🔗 Интеграция с ЖАР

C++ core v2 се използва автоматично чрез Python моста без промяна на ЖАР кода:

```zhar
# ЖАР код остава непроменен
нека числа = [1, 2, 3, 4, 5]
нека сума = сума_на_вектор(числа)  # Използва C++ core автоматично
```

## 🚦 CI/CD

GitHub Actions workflow (`.github/workflows/cpp-core.yml`):
- Build на Ubuntu latest/22.04
- Тестове с/без sanitizers
- Forgejo-съвместим формат

## 📝 Лиценз

MIT (същото като основния проект)

## 🤝 Принос

1. Fork проекта
2. Създай feature branch
3. Добави тестове за нови функции
4. Submit pull request

---

**ЖАР C++ Core v2** - Високопроизводителен native backend за ЖАР! 🚀


