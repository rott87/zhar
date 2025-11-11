# ЖАР C++ Core v2 - Тестване, Качество и Безопасност

## 📋 Преглед

Пълна инфраструктура за тестване, качество и безопасност:
- **Unit тестове**: GoogleTest за всички компоненти
- **Property-based тестове**: RapidCheck за генератори
- **Fuzz тестове**: libFuzzer за compile_to_zir() и exec()
- **Sanitizers**: ASan/UBSan/TSan в CI
- **Benchmarks**: Google Benchmark за производителност

## 🧪 Unit тестове (GoogleTest)

### Компоненти

**Лексер** (`tests/unit/test_lexer.cpp`):
- Tokenization на различни типове токени
- Български ключови думи
- Source location tracking
- Error handling

**Парсър** (`tests/unit/test_parser.cpp`):
- Парсиране на statements и expressions
- Error recovery
- AST generation

**Типизатор** (`tests/unit/test_typechecker.cpp`):
- Type checking на различни типове
- Type mismatch errors
- Undefined variable detection

**VM** (`tests/unit/test_vm.cpp`):
- Изпълнение на ZIR програми
- Аритметични операции
- Variable storage/loading
- Error handling (division by zero)

**ZIR** (`tests/unit/test_zir.cpp`):
- Chunk операции
- Сериализация/десериализация
- Format validation

### Изпълнение

```bash
cd core/native/cpp
mkdir build && cd build
cmake .. -DZHAR_ENABLE_TESTS=ON
cmake --build .
./zhar_unit_tests

# Или чрез CTest
ctest --output-on-failure -V
```

## 🔬 Property-based тестове (RapidCheck)

### Генератори

**Лексер** (`tests/property/test_lexer_property.cpp`):
- Валидни източници не трябва да произвеждат грешки
- Tokenization трябва да е детерминистична

**Парсър** (`tests/property/test_parser_property.cpp`):
- Валидни изрази трябва да се парсират успешно
- Парсирането трябва да е консистентно

### Активиране

```bash
cmake .. -DZHAR_ENABLE_PROPERTY_TESTS=ON
cmake --build .
./zhar_property_tests
```

**Забележка**: RapidCheck трябва да е инсталиран:
```bash
# Ubuntu/Debian
sudo apt-get install rapidcheck-dev

# Или чрез vcpkg
vcpkg install rapidcheck
```

## 🎯 Fuzz тестове (libFuzzer)

### Targets

**compile_to_zir** (`fuzz_targets/fuzz_compile_to_zir.cpp`):
- Fuzz на compile_to_zir() функцията
- Открива crashes и memory errors

**exec** (`fuzz_targets/fuzz_exec.cpp`):
- Fuzz на exec() функцията
- Открива runtime errors

### Активиране

```bash
# Clang с libFuzzer
cmake .. -DZHAR_ENABLE_FUZZING=ON \
         -DCMAKE_C_COMPILER=clang \
         -DCMAKE_CXX_COMPILER=clang++
cmake --build .

# Изпълнение
./fuzz_compile_to_zir corpus/ -max_total_time=300
./fuzz_exec corpus/ -max_total_time=300
```

**Забележка**: libFuzzer изисква Clang компилатор.

## 🛡️ Sanitizers (ASan/UBSan/TSan)

### Активиране

```bash
cmake .. -DCMAKE_BUILD_TYPE=Debug \
         -DZHAR_ENABLE_SANITIZERS=ON
cmake --build .

# Environment variables
export ASAN_OPTIONS=detect_leaks=1:abort_on_error=1
export UBSAN_OPTIONS=print_stacktrace=1:abort_on_error=1
export TSAN_OPTIONS=halt_on_error=1

./zhar_unit_tests
```

### Какво откриват

**AddressSanitizer (ASan)**:
- Buffer overflows
- Use-after-free
- Memory leaks
- Double free

**UndefinedBehaviorSanitizer (UBSan)**:
- Integer overflow
- Null pointer dereference
- Invalid shifts
- Division by zero

**ThreadSanitizer (TSan)**:
- Data races
- Deadlocks
- Lock order violations

### CI интеграция

Sanitizers се активират автоматично в CI за Debug builds:
```yaml
- DZHAR_ENABLE_SANITIZERS=ON
env:
  ASAN_OPTIONS: detect_leaks=1:abort_on_error=1
  UBSAN_OPTIONS: print_stacktrace=1:abort_on_error=1
```

## ⚡ Benchmarks (Google Benchmark)

### Компоненти

**Лексер** (`tests/bench/bench_lexer.cpp`):
- Tokenization производителност
- Complexity analysis

**Парсър** (`tests/bench/bench_parser.cpp`):
- Parsing производителност
- Scalability

**VM** (`tests/bench/bench_vm.cpp`):
- Execution speed
- Instruction throughput

### Изпълнение

```bash
cmake .. -DZHAR_ENABLE_BENCHMARKS=ON
cmake --build .
./zhar_benchmarks

# С опции
./zhar_benchmarks --benchmark_min_time=0.1 --benchmark_repetitions=3
```

### Резултати

Benchmarks показват:
- Време за изпълнение
- Complexity (O(n), O(n log n), etc.)
- Throughput (операции/секунда)

## 🔧 CMake опции

```bash
cmake .. \
  -DZHAR_ENABLE_TESTS=ON              # Unit тестове (GoogleTest)
  -DZHAR_ENABLE_PROPERTY_TESTS=ON     # Property-based (RapidCheck)
  -DZHAR_ENABLE_FUZZING=ON            # Fuzz targets (libFuzzer)
  -DZHAR_ENABLE_SANITIZERS=ON         # Sanitizers (ASan/UBSan/TSan)
  -DZHAR_ENABLE_BENCHMARKS=ON         # Benchmarks (Google Benchmark)
```

## 📊 CI/CD

GitHub Actions автоматично изпълнява:
1. **Unit тестове** - на всеки build
2. **Sanitizers** - на Debug builds
3. **Benchmarks** - на Release builds

Виж `.github/workflows/cpp-core.yml` за детайли.

## 📈 Метрики за качество

### Покритие

```bash
# С gcov
cmake .. -DCMAKE_BUILD_TYPE=Debug \
         -DCMAKE_CXX_FLAGS="--coverage"
cmake --build .
./zhar_unit_tests
gcov zhar_cpp_core.cpp
```

### Статичен анализ

```bash
# Clang Static Analyzer
scan-build cmake ..
scan-build cmake --build .

# cppcheck
cppcheck --enable=all --std=c++17 .
```

## 🎯 Best Practices

1. **Винаги тествайте преди commit**
   ```bash
   ./build.sh Release  # Build + tests
   ```

2. **Използвайте sanitizers за Debug builds**
   ```bash
   cmake .. -DCMAKE_BUILD_TYPE=Debug -DZHAR_ENABLE_SANITIZERS=ON
   ```

3. **Fuzz критични функции**
   ```bash
   ./fuzz_compile_to_zir corpus/ -max_total_time=600
   ```

4. **Benchmark горещите пътеки**
   ```bash
   ./zhar_benchmarks --benchmark_filter=VM
   ```

## 🚨 Troubleshooting

### GoogleTest не се компилира
```bash
# Проверка на интернет (FetchContent изисква git)
git --version
```

### Sanitizers не работят
- Уверете се, че използвате **Debug** build
- Проверка на компилатора (GCC/Clang)
- Sanitizers не работят с оптимизации

### libFuzzer не работи
- Изисква Clang компилатор
- Проверка: `clang --version`

---

**ЖАР C++ Core v2** - Надеждно тестване и качество! 🚀


