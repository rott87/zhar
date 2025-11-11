# ЖАР C++ Core v2 - Тестване

## GoogleTest тестове

Проектът използва **GoogleTest** за unit тестове. Тестовете се компилират автоматично при `ZHAR_ENABLE_TESTS=ON` (по подразбиране).

### Структура на тестовете

```
tests/
├── test_vectors.cpp    # Тестове за векторни операции
└── test_version.cpp    # Тестове за version функция
```

### Компилиране и изпълнение

```bash
cd core/native/cpp
mkdir build && cd build

# С тестове (по подразбиране)
cmake .. -DZHAR_ENABLE_TESTS=ON
cmake --build . -j$(nproc)

# Изпълнение
./zhar_cpp_core_tests

# Или чрез CTest
ctest --output-on-failure -V
```

### Покритие на тестове

**Version тестове:**
- `VersionTest.VersionString` - проверка на версията
- `VersionTest.VersionNotNull` - проверка за NULL
- `VersionTest.VersionFormat` - проверка на формата
- `VersionTest.VersionConsistent` - консистентност

**Vector Sum тестове (i64/f64):**
- Малки масиви
- Големи масиви (> 100K елемента)
- Празни масиви
- NULL указатели

**Vector Dot Product тестове (i64/f64):**
- Основни операции
- Нулеви вектори
- Големи вектори

**Vector Add тестове (i64/f64):**
- In-place операции
- Out-of-place операции
- NULL указатели
- Празни масиви

**Performance тестове:**
- Големи масиви (1M+ елемента)
- Проверка на производителността

### Филтриране на тестове

```bash
# Само version тестове
./zhar_cpp_core_tests --gtest_filter=VersionTest.*

# Само vector sum тестове
./zhar_cpp_core_tests --gtest_filter=*Sum*

# Конкретен тест
./zhar_cpp_core_tests --gtest_filter=VectorSumI64Test.SmallArray
```

### Verbose output

```bash
./zhar_cpp_core_tests --gtest_color=yes --gtest_brief=1
```

---

## Sanitizers (ASan/UBSan/TSan)

**AddressSanitizer (ASan)**, **UndefinedBehaviorSanitizer (UBSan)** и **ThreadSanitizer (TSan)** се активират с опцията `ZHAR_ENABLE_SANITIZERS=ON` (само за Debug build).

### Активиране

```bash
cd core/native/cpp
mkdir build-debug && cd build-debug

cmake .. \
    -DCMAKE_BUILD_TYPE=Debug \
    -DZHAR_ENABLE_SANITIZERS=ON \
    -DZHAR_ENABLE_TESTS=ON

cmake --build . -j$(nproc)
```

### Изпълнение с Sanitizers

```bash
# Настройка на environment variables
export ASAN_OPTIONS=detect_leaks=1:abort_on_error=1:print_stats=1
export UBSAN_OPTIONS=print_stacktrace=1:abort_on_error=1
export TSAN_OPTIONS=halt_on_error=1

# Изпълнение на тестове
./zhar_cpp_core_tests
```

### Какво откриват Sanitizers

**AddressSanitizer (ASan):**
- Buffer overflows
- Use-after-free
- Memory leaks
- Double free
- Stack/buffer overflow

**UndefinedBehaviorSanitizer (UBSan):**
- Integer overflow
- Null pointer dereference
- Invalid shifts
- Division by zero
- Out-of-bounds access

**ThreadSanitizer (TSan):**
- Data races
- Deadlocks
- Lock order violations
- Thread leaks

### Примерни резултати

```bash
# Ако има memory leak
==12345==ERROR: LeakSanitizer: detected memory leaks
==12345==Direct leak of 40 bytes in 1 object allocated from:
    #0 0x7f8b2c3d4e80 in malloc
    #1 0x55a1b2c3d5a0 in zhar_vector_sum_i64

# Ако има buffer overflow
==12345==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x6020000000f0
READ of size 8 at 0x6020000000f0 thread T0
```

### Комбиниране с Valgrind

Sanitizers и Valgrind не могат да се използват едновременно. За production debugging използвайте:

```bash
# Valgrind (без sanitizers)
valgrind --leak-check=full \
         --show-leak-kinds=all \
         --track-origins=yes \
         ./zhar_cpp_core_tests
```

---

## CI/CD интеграция

GitHub Actions workflow (`.github/workflows/cpp-core.yml`) автоматично изпълнява:

1. **Release build** - без sanitizers
2. **Debug build** - с sanitizers

```yaml
- name: Run tests
  env:
    ASAN_OPTIONS: detect_leaks=1
    UBSAN_OPTIONS: print_stacktrace=1
  run: |
    ctest --output-on-failure -V
```

---

## Best Practices

### 1. Винаги тествайте преди commit

```bash
./build.sh Release  # Build + tests
```

### 2. Използвайте sanitizers за Debug builds

```bash
cmake .. -DCMAKE_BUILD_TYPE=Debug -DZHAR_ENABLE_SANITIZERS=ON
```

### 3. Проверявайте coverage (ако е налично)

```bash
# С gcov
cmake .. -DCMAKE_BUILD_TYPE=Debug -DCMAKE_CXX_FLAGS="--coverage"
cmake --build .
./zhar_cpp_core_tests
gcov zhar_cpp_core.cpp
```

### 4. Тествайте с различни размери

- Малки масиви (< 100 елемента)
- Средни масиви (100-10000)
- Големи масиви (> 10000 - OpenMP)

---

## Troubleshooting

### GoogleTest не се компилира

```bash
# Проверка на интернет връзката (FetchContent изисква git)
git --version

# Ръчно инсталиране на GoogleTest
sudo apt-get install libgtest-dev
# След това променете CMakeLists.txt да използва find_package вместо FetchContent
```

### Sanitizers не работят

- Уверете се, че използвате **Debug** build
- Проверка на компилатора (GCC/Clang)
- Sanitizers не работят с оптимизации (`-O3`)

### Тестовете са бавни

- Sanitizers забавяват изпълнението значително
- Използвайте Release build за performance тестове
- Фитрирайте тестове с `--gtest_filter`

---

**ЖАР C++ Core v2** - Надеждно тестване с GoogleTest и Sanitizers! 🧪


