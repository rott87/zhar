# 📚 Примери за изпитване на ядрата

## 🎯 Цел

Системата от примери в `examples/` служи за:

1. **Функционален тест** - Проверка дали ядрото работи правилно
2. **Сравнение на поведение** - Гарантиране на еднакво поведение между ядрата
3. **Основа за бенчмаркове** - Стандартизирани примери за производителност

---

## 📁 Структура на примерите

Примерите са организирани в 4 нива на трудност:

### Ниво 1: Лесни (`01_lesni/`)

Основни конструкции на езика:
- Печат и изход
- Променливи и изрази
- Аритметика и приоритет на операциите
- Условни конструкции (ако/иначе)

**Примери:**
- `01_hello_svyat.zhar` - Базов печат
- `02_prosti_smetki.zhar` - Аритметика
- `03_uslovie_sign.zhar` - Условия

### Ниво 2: Леко трудни (`02_leko_trudni/`)

Цикли, списъци и базови алгоритми:
- Цикли (докато, за)
- Работа със списъци
- Акумулация и агрегация
- Комбинирани условия

**Примери:**
- `04_sum_1_do_100.zhar` - Сума с цикъл
- `05_fizzbuzz.zhar` - Комбинирани условия
- `06_max_v_spisak.zhar` - Максимум в списък

### Ниво 3: Трудни (`03_trudni/`)

Рекурсия и по-сложни структури:
- Рекурсивни функции
- Вложени цикли
- Матрици и многомерни структури

**Примери:**
- `07_factorial_recursive.zhar` - Рекурсия
- `08_mnojenie_matrici_3x3.zhar` - Матрични операции

### Ниво 4: Много трудни (`04_mnogo_trudni/`)

Сложни алгоритми и оптимизации:
- Сложни алгоритми (QuickSort)
- Сравнение на различни подходи
- Оптимизации и производителност

**Примери:**
- `09_quick_sort.zhar` - QuickSort алгоритъм
- `10_fibonacci_benchmark.zhar` - Сравнение на подходи

---

## 🚀 Как да стартираш примерите

### Python ядро

```bash
# От корена на проекта
zhar run examples/01_lesni/01_hello_svyat.zhar

# Или директно
python -m core.vm examples/01_lesni/01_hello_svyat.zhar
```

### Rust ядро

```bash
# Когато Rust core е компилиран
cd rust_core
cargo run --release -- examples/../examples/01_lesni/01_hello_svyat.zhar
```

### Native ядро (C++)

```bash
# Когато C++ core е компилиран
./build/zhar_cpp_core examples/01_lesni/01_hello_svyat.zhar
```

---

## ✅ Критерии за успех

За да се счита едно ядро за **минимално работещо**, то трябва да:

1. ✅ Изпълнява успешно всички 10 примера
2. ✅ Дава същите резултати като останалите ядра
3. ✅ Няма критични грешки или crash-ове
4. ✅ Обработва правилно всички конструкции:
   - Печат и изход
   - Променливи и изрази
   - Условни конструкции
   - Цикли (докато, за)
   - Функции и рекурсия
   - Списъци и матрици

---

## 📊 Проследяване на прогреса

Прогресът се проследява в [`examples/CORES_PROGRESS.md`](../examples/CORES_PROGRESS.md).

Таблицата показва:
- Статус на всеки пример за всяко ядро
- Бележки и разлики в поведението
- Статистика по ядра и нива

---

## 🔧 Автоматизация

### Скрипт за изпълнение

Създай `scripts/run_examples.sh`:

```bash
#!/bin/bash
# Изпълнява всички примери през определено ядро

CORE=$1  # python, rust, native

if [ -z "$CORE" ]; then
    echo "Usage: $0 <python|rust|native>"
    exit 1
fi

# Обхождане на всички .zhar файлове
find examples/ -name "*.zhar" | while read file; do
    echo "Running: $file"
    
    case $CORE in
        python)
            zhar run "$file" || echo "FAIL: $file"
            ;;
        rust)
            cd rust_core && cargo run --release -- "../$file" || echo "FAIL: $file"
            ;;
        native)
            ./build/zhar_cpp_core "$file" || echo "FAIL: $file"
            ;;
    esac
done
```

### CI интеграция

Добави в `.github/workflows/ci.yml`:

```yaml
jobs:
  examples-python-core:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
      - run: pip install -e .
      - run: ./scripts/run_examples.sh python
```

---

## 📝 Добавяне на нов пример

### Стъпки

1. **Избери ниво на трудност**
   - Лесно → `01_lesni/`
   - Леко трудно → `02_leko_trudni/`
   - Трудно → `03_trudni/`
   - Много трудно → `04_mnogo_trudni/`

2. **Създай файл**
   - Формат: `NN_име.zhar`
   - Номерацията трябва да е последователна

3. **Добави коментари**
   ```zhar
   # Име на примера
   # Описание на задачата
   
   # Очаквани резултати:
   # - ...
   # - ...
   ```

4. **Обнови документацията**
   - Добави в `examples/README.md`
   - Добави в `examples/CORES_PROGRESS.md`
   - Обнови тази документация (ако е необходимо)

5. **Тествай**
   - Тествай примера през всички ядра
   - Увери се, че дава очакваните резултати

### Шаблон

```zhar
# Име на примера
# Кратко описание

# Очаквани резултати:
# - ...

# Код тук
```

---

## 🔮 Бъдещо разширяване

### Следваща вълна примери (+10)

Планирани категории:
- **Алгоритми:** Binary Search, Merge Sort, Graph traversal
- **Структури от данни:** Stack, Queue, Tree, Hash table
- **I/O операции:** File reading/writing, Network operations
- **Грешки и обработка:** Exception handling, Error recovery
- **Паралелизъм:** Threading, Async operations

### Stress/Benchmark профили

- **Stress тестове:** Големи списъци, дълбока рекурсия
- **Benchmark профили:** Стандартизирани тестове за производителност
- **Memory профили:** Тестове за memory leaks и оптимизации

---

## 📚 Допълнителни ресурси

- [`examples/README.md`](../examples/README.md) - Основна документация
- [`examples/CORES_PROGRESS.md`](../examples/CORES_PROGRESS.md) - Таблица за проследяване
- [`docs/PERFORMANCE_IMPROVEMENTS.md`](PERFORMANCE_IMPROVEMENTS.md) - Производителност

---

**Дата:** 2025-01-27  
**Версия:** 1.0  
**Поддържа се от:** ЖАР Core Team

