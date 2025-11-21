# Go Ядро - Test Suite

Comprehensive test suite за Go ядрото на ЖАР.

## 📋 Структура на тестовете

### `test_go_core.py` - Основни тестове

Покрива всички функции на Go ядрото:

- **TestGoCoreBasic** - Базови функции (version, thread management, status strings)
- **TestMatrixOperations** - Матрични операции (matmul, batch matmul)
- **TestActivationFunctions** - Activation функции (ReLU с различни edge cases)
- **TestMLFunctions** - ML функции (softmax, layer norm, batch norm, dropout)
- **TestUtilityFunctions** - Utility функции (number processing, string operations)
- **TestErrorHandling** - Error handling и validation
- **TestPerformance** - Performance benchmarks (маркирани като `slow`)

### `test_go_integration.py` - Integration тестове

Тества интеграцията с ЖАР системата:

- **TestFFIIntegration** - FFI интеграция и backend detection
- **TestPythonWrappers** - Python wrapper функции
- **TestEndToEnd** - End-to-end сценарии (ML pipeline)
- **TestCompatibility** - Съвместимост с NumPy и различни memory layouts

## 🚀 Използване

### Бърз старт

```bash
cd core/native/go

# Компилиране и тестване
./build_go.sh --test

# Или директно тестване
./run_tests.sh
```

### С pytest директно

```bash
# Всички тестове
export ZHAR_NATIVE=go
pytest test_go_core.py test_go_integration.py -v

# Конкретен тест клас
pytest test_go_core.py::TestMatrixOperations -v

# Конкретен тест
pytest test_go_core.py::TestMatrixOperations::test_matmul_basic -v

# С performance тестове
pytest test_go_core.py -v -m slow

# С coverage
pytest test_go_core.py test_go_integration.py --cov=. --cov-report=html
```

### С run_tests.sh скрипта

```bash
# Всички тестове
./run_tests.sh

# С performance тестове
./run_tests.sh --perf
```

## 📊 Test Coverage

### Покрити функции

✅ **Основни операции:**
- `ZharGetVersion` - Version информация
- `ZharSetNumThreads` - Thread management
- `ZharGetStatusString` - Status messages

✅ **Матрични операции:**
- `ZharMatmulF32` - Matrix multiplication (различни размери)
- `ZharBatchMatmulF32` - Batch matrix multiplication

✅ **Activation функции:**
- `ZharReluInplaceF32` - ReLU activation (различни edge cases)

✅ **ML функции:**
- `ZharSoftmaxF32` - Softmax (с numerical stability тестове)
- `ZharLayerNormF32` - Layer normalization
- `ZharBatchNormF32` - Batch normalization
- `ZharDropoutF32` - Dropout (experimental)

✅ **Utility функции:**
- `ZharProcessNumberArray` - Number processing
- `ZharStringOperations` - String operations (Bulgarian support)

✅ **Python Wrappers:**
- `matmul_f32` - Matrix multiplication wrapper
- `relu_inplace_f32` - ReLU wrapper
- `softmax_f32` - Softmax wrapper
- `batch_matmul_f32` - Batch matmul wrapper

✅ **Integration:**
- Backend detection
- FFI integration
- Error handling
- NumPy compatibility

## 🧪 Test Scenarios

### Edge Cases

- Малки матрици (1x1)
- Големи матрици (256x256+)
- Всички отрицателни стойности
- Всички положителни стойности
- Нулеви размери
- Null pointers
- Невалидни размери

### Performance Tests

- Matrix multiplication: 64x64, 128x128, 256x256
- ReLU: 1K, 10K, 100K elements
- Batch operations: различни batch sizes

### Integration Tests

- End-to-end ML pipeline
- Batch processing
- NumPy compatibility
- Memory layout (C/Fortran order)

## ⚙️ Конфигурация

### Environment Variables

```bash
# Използвай Go backend
export ZHAR_NATIVE=go

# Thread configuration
export GOMAXPROCS=4
```

### Pytest Markers

Тестовете използват pytest markers:

- `@pytest.mark.slow` - Бавни performance тестове
- `@pytest.mark.skipif` - Skip ако Go backend не е наличен

### Skip Conditions

Тестовете автоматично се пропускат ако:
- Go backend не е компилиран
- `ZHAR_NATIVE` не е зададен на `go`
- FFI модулът не е наличен

## 📈 Очаквани резултати

### Успешни тестове

При нормална работа трябва да видите:

```
✅ Базовите тестове преминаха
✅ Тестовете за матрични операции преминаха
✅ Тестовете за activation функции преминаха
✅ Тестовете за ML функции преминаха (или warnings за experimental)
✅ Тестовете за utility функции преминаха
✅ Тестовете за error handling преминаха
✅ Integration тестовете преминаха
```

### Известни проблеми

Някои тестове могат да се провалят поради:

1. **String operations** - Buffer size ограничения
2. **Dropout** - Experimental функция с memory issues
3. **Performance** - Може да варира в зависимост от системата

## 🔧 Troubleshooting

### Тестовете не се изпълняват

```bash
# Проверка на Go backend
export ZHAR_NATIVE=go
python3 -c "from ffi import BACKEND; print(BACKEND)"

# Компилиране на Go ядрото
./build_go.sh

# Проверка на библиотеката
ls -la libzhar_go_kernels.so
```

### Import грешки

```bash
# Проверка на Python path
python3 -c "import sys; print('\n'.join(sys.path))"

# Ръчен import test
cd ..
python3 -c "from core.native.ffi import *; print('OK')"
```

### Performance тестове са бавни

Performance тестовете са маркирани като `slow` и могат да отнемат време. За да ги пропуснете:

```bash
pytest test_go_core.py -v -m "not slow"
```

## 📝 Добавяне на нови тестове

### Структура

```python
class TestNewFeature:
    """Тестове за нова функция"""
    
    def test_basic(self):
        """Базов тест"""
        # Arrange
        # Act
        # Assert
    
    def test_edge_case(self):
        """Edge case тест"""
        # ...
```

### Best Practices

1. Използвай `pytest.skip()` за optional функции
2. Проверявай за `hasattr(LIB, 'FunctionName')` преди извикване
3. Използвай `np.testing.assert_allclose()` за floating point сравнения
4. Маркирай бавните тестове с `@pytest.mark.slow`
5. Добавяй docstrings за всеки тест

## 🎯 Следващи стъпки

- [ ] Добавяне на property-based тестове (hypothesis)
- [ ] Fuzzing тестове за edge cases
- [ ] Memory leak тестове
- [ ] Thread safety тестове
- [ ] Cross-platform тестове

---

**Последна актуализация:** 2025-01-XX

