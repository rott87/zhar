# ЖАР (Zhar) Examples - Примери и демонстрации

Тази директория съдържа всички примери, демонстрации и тестове за ЖАР програмния език.

**Важно:** Всички примери за тестване са винаги в папка `examples/`. Никакви `.zhar` примери не трябва да са в `tests/`.

## 📁 Структура

### `/golden/` - Golden файлове за регресионно тестване
Канонични примери за валидация на лексера, парсера и компилатора.

- `hello_world.zhar` - Базов "Здравей, свят!" пример
- `arithmetic.zhar` - Аритметични операции
- `expressions.zhar` - Изрази
- `functions.zhar` - Функции
- `if_else.zhar` - Условни конструкции
- `literals.zhar` - Литерали
- `loops.zhar` - Цикли

**Използване:** `tests/golden/test_golden_files.py`

### `/parser_tests/` - Parser тестове
Примери за тестване на парсера и различни синтактични конструкции.

- `test_01.zhar` до `test_10.zhar` - Различни синтактични примери

**Използване:** Тестване на парсера

### `/quickstart/` - Quickstart примери
Примери от QUICKSTART документацията, използвани за тестване.

- `basic_examples.zhar` - Базови примери (променливи, печат)
- `function_example.zhar` - Пример с функции
- `conditional_example.zhar` - Пример с условия
- `import_example.zhar` - Пример с импортиране
- `loop_example.zhar` - Пример с цикли

**Използване:** `tests/test_quickstart.py`

### `/basic/` - Основни примери
- `hello.zhar` - "Hello World" пример
- `demo.zhar` - Основна демонстрация на Zhar
- `ex01_hello.zhar` - `ex15_power.zhar` - Систематични примери с `.expect` файлове
- `fib.zhar`, `t1.zhar`, `t2.zhar`, `two.zhar` - Различни малки примери
- `проба*.zhar` - Експериментални примери

### `/tests/` - Функционални тестове
Файлови операции, контролни структури, индексиране и срезове, време и криптография, грешки и изключения.

- Файлови операции: `test_files.zhar`, `test_files_simple.zhar`
- Контролни структури: `test_for_simple.zhar`, `test_for_noprint.zhar`
- Индексиране и срезове: `test_indexing.zhar`, `test_simple_slice.zhar`
- Време и криптография: `test_time.zhar`, `test_crypto_json.zhar`
- Грешки и изключения: `test_exceptions.zhar`, `test_auto_errors.zhar`
- PHP специфични: `test_php_direct.zhar`, `test_php_simple.zhar`

### `/bridges/` - Bridge (FFI) примери и тестове
#### Sprint 4 Unified Bridge API:
- `test_bridge_basic.zhar` - Основни bridge тестове (Python/Ruby/PHP)
- `test_bridge_unified.zhar` - Унифициран bridge синтаксис тестове
- `test_new_names.zhar` - Нова наименувания (Извикай/Настрой)
- `test_simple_bridge.zhar` - Прости bridge примери

#### Конкретни bridge демонстрации:
- `python_stdlib_demo.zhar` - Python standard library примери
- `ruby_demo.zhar`, `ruby_stdlib_demo.zhar` - Ruby bridge примери  
- `php_demo.zhar`, `php_oop_demo.zhar`, `php_stdlib_demo.zhar` - PHP bridge примери
- `complex_demo.zhar` - Сложни математически операции
- `linalg_demo.zhar` - Линейна алгебра демонстрации
- `stdlib_demo.zhar` - Zhar standard library примери

### `/advanced/` - Напреднали примери
- `calculator_complete.zhar` - Пълен калкулатор
- `calculator_comprehensive.zhar` - Комплексен калкулатор
- `calculator_interactive.zhar` - Интерактивен калкулатор
- `calculator_scientific.zhar` - Научен калкулатор

### `/calculators/` - Калкулатори
- `геометричен_калкулатор.zhar` - Геометричен калкулатор
- `мой_калкулатор.zhar` - Потребителски калкулатор
- `мостов_калкулатор.zhar` - Калкулатор с мостове

### `/1_9_algebra_mathematics/` - Алгебра и математика (v1.9)
- `01_polynomial_operations.zhar` - Полиномни операции
- `02_gcd_lcm_operations.zhar` - НОД и НОК операции
- `03_modular_arithmetic.zhar` - Модулна аритметика
- `04_matrix_operations.zhar` - Матрични операции
- `05_linear_systems.zhar` - Линейни системи
- `06_determinants_analysis.zhar` - Детерминанти и анализ
- `07_gaussian_elimination.zhar` - Гаусова елиминация
- `08_polynomial_interpolation.zhar` - Полиномна интерполация
- `09_numerical_roots.zhar` - Числени корени
- `10_network_analysis.zhar` - Мрежов анализ

### `/1_9_mathematics/` - Математика (v1.9)
Разширени математически примери

### `/1_9_demos/` - Демонстрации (v1.9)
- `demo_1_9_simple.zhar` - Проста демонстрация
- `demo_session_1_9.zhar` - Демо сесия
- `математика_демо.zhar` - Математическа демонстрация
- `структури_демо.zhar` - Демонстрация на структури
- `тестове_демо.zhar` - Демонстрация на тестове

### `/1.9.1/` - Примери за версия 1.9.1
- `basic_attributes.zhar` - Основни атрибути
- `nested_objects.zhar` - Вложени обекти
- `object_methods.zhar` - Методи на обекти
- `person_example.zhar` - Пример с Person
- `point_geometry.zhar` - Геометричен пример

### `/legacy_1_8/` - Примери от версия 1.8
- `basic_demo.zhar` - Основна демонстрация
- `demo_1_8.zhar` - Демо за версия 1.8
- `demo_working.zhar` - Работещо демо

### `/tutorial/` - Уроци
Уроци и примери за обучение

### `/mlx/` - MLX примери
- `linear_law.zhar` - Линеен закон
- `monotone_regression.zhar` - Монотонна регресия
- `parity_with_proof.zhar` - Парност с доказателство

### `/kernels/` - Kernel примери
- `simple_test.zhar` - Прост тест
- `test_ml_integration.py` - ML интеграция
- `test_native.zhar` - Native тест

## Изпълнение на примерите

Всички примери могат да се изпълнят със:

```bash
# От root директорията на проекта
python -m cli.zhar run examples/basic/hello.zhar
python -m cli.zhar run examples/golden/hello_world.zhar
python -m cli.zhar run examples/quickstart/function_example.zhar
python -m cli.zhar run examples/tests/test_factorial.zhar
```

## Тестване на примерите

### Comprehensive test runner
```bash
# Тестване на всички примери
python scripts/test_all_examples_comprehensive.py
```

### Golden files тестове
```bash
# Тестване на golden файлове
pytest tests/golden/test_golden_files.py -v
```

### Quickstart тестове
```bash
# Тестване на quickstart примери
pytest tests/test_quickstart.py -v
```

## Sprint 4 Bridge Examples

Унифицирания bridge API позволява еднакъв синтаксис за всички мостове:

```zhar
// Python
резултат = Извикай("python::math.sqrt", 16)

// Ruby  
текст = Извикай("ruby::String.upcase", "hello")

// PHP
хеш = Извикай("php::md5", "data")

// Конфигурация
Настрой("python", "timeout", 10)
```

Вижте `bridges/test_new_names.zhar` за пълни примери.

## Организация

**Важно правило:** Всички примери за тестване са винаги в папка `examples/`. Никакви `.zhar` примери не трябва да са в `tests/`.

- `examples/golden/` - Golden файлове за регресионно тестване
- `examples/parser_tests/` - Parser тестове
- `examples/quickstart/` - Quickstart примери
- `examples/tests/` - Функционални тестове
- `examples/basic/` - Основни примери
- `examples/bridges/` - Bridge примери
- `examples/advanced/` - Напреднали примери
- `examples/calculators/` - Калкулатори
- `examples/1_9_*/` - Примери за версия 1.9
- `examples/legacy_1_8/` - Примери от версия 1.8
- `examples/tutorial/` - Уроци
- `examples/mlx/` - MLX примери
- `examples/kernels/` - Kernel примери
