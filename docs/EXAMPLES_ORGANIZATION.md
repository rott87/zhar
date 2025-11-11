# Организация на примерите за тестване

## Правило

**Всички примери за тестване са винаги в папка `examples/`. Никакви `.zhar` примери не трябва да са в `tests/`.**

## Структура

### `examples/golden/` - Golden файлове

Канонични примери за регресионно тестване. Тези файлове се използват за валидация на лексера, парсера и компилатора.

**Файлове:**
- `hello_world.zhar` - Базов "Здравей, свят!" пример
- `arithmetic.zhar` - Аритметични операции
- `expressions.zhar` - Изрази
- `functions.zhar` - Функции
- `if_else.zhar` - Условни конструкции
- `literals.zhar` - Литерали
- `loops.zhar` - Цикли

**Тестове:** `tests/golden/test_golden_files.py`

### `examples/parser_tests/` - Parser тестове

Примери за тестване на парсера и различни синтактични конструкции.

**Файлове:**
- `test_01.zhar` до `test_10.zhar` - Различни синтактични примери

**Тестове:** Тестване на парсера

### `examples/quickstart/` - Quickstart примери

Примери от QUICKSTART документацията, използвани за тестване.

**Файлове:**
- `basic_examples.zhar` - Базови примери (променливи, печат)
- `function_example.zhar` - Пример с функции
- `conditional_example.zhar` - Пример с условия
- `import_example.zhar` - Пример с импортиране
- `loop_example.zhar` - Пример с цикли

**Тестове:** `tests/test_quickstart.py`

### `examples/tests/` - Функционални тестове

Файлови операции, контролни структури, индексиране и срезове, време и криптография, грешки и изключения.

**Файлове:**
- Файлови операции: `test_files.zhar`, `test_files_simple.zhar`
- Контролни структури: `test_for_simple.zhar`, `test_for_noprint.zhar`
- Индексиране и срезове: `test_indexing.zhar`, `test_simple_slice.zhar`
- Време и криптография: `test_time.zhar`, `test_crypto_json.zhar`
- Грешки и изключения: `test_exceptions.zhar`, `test_auto_errors.zhar`
- PHP специфични: `test_php_direct.zhar`, `test_php_simple.zhar`

### Други поддиректории

- `examples/basic/` - Основни примери
- `examples/bridges/` - Bridge примери
- `examples/advanced/` - Напреднали примери
- `examples/calculators/` - Калкулатори
- `examples/1_9_*/` - Примери за версия 1.9
- `examples/legacy_1_8/` - Примери от версия 1.8
- `examples/tutorial/` - Уроци
- `examples/mlx/` - MLX примери
- `examples/kernels/` - Kernel примери

## Миграция от `tests/` към `examples/`

### Преместени файлове

1. **Golden файлове:**
   - `tests/golden/*.zhar` → `examples/golden/*.zhar`
   - Актуализиран: `tests/golden/test_golden_files.py`

2. **Parser тестове:**
   - `tests/parser/*.zhar` → `examples/parser_tests/*.zhar`

3. **Quickstart примери:**
   - Hardcoded примери в `tests/test_quickstart.py` → `examples/quickstart/*.zhar`
   - Актуализиран: `tests/test_quickstart.py`

### Актуализирани тестове

- `tests/golden/test_golden_files.py` - Чете от `examples/golden/`
- `tests/test_quickstart.py` - Чете от `examples/quickstart/`
- `tests/test_vm.py` - Използва `examples/hello.zhar` или `examples/golden/hello_world.zhar`

### Актуализирана документация

- `examples/README.md` - Актуализирана структура
- `core/native/cpp/ACCEPTANCE_CHECKLIST.md` - Актуализиран път към golden файлове
- `docs/reports/ZHAR_EXAMPLES_TESTING_REPORT.md` - Актуализиран път към parser тестове

## Чеклист за разработчици

### При добавяне на нов тест с примери

- [ ] Създай `.zhar` файлове в `examples/` (подходяща поддиректория)
- [ ] Актуализирай теста да чете от `examples/`
- [ ] Не създавай `.zhar` файлове в `tests/`
- [ ] Документирай в `examples/README.md` ако е необходимо

### При реорганизация

- [ ] Премести всички `.zhar` файлове от `tests/` към `examples/`
- [ ] Актуализирай тестовете да четат от `examples/`
- [ ] Актуализирай документацията
- [ ] Актуализирай скриптове (ако е необходимо)

## Използване

### Тестване на примери

```bash
# Comprehensive test runner (тества всички примери)
python scripts/test_all_examples_comprehensive.py

# Golden files тестове
pytest tests/golden/test_golden_files.py -v

# Quickstart тестове
pytest tests/test_quickstart.py -v
```

### Изпълнение на примери

```bash
# От root директорията на проекта
python -m cli.zhar run examples/golden/hello_world.zhar
python -m cli.zhar run examples/quickstart/function_example.zhar
python -m cli.zhar run examples/parser_tests/test_01.zhar
```

## Референции

- `examples/README.md` - Пълна структура на примерите
- `tests/golden/test_golden_files.py` - Golden files тестове
- `tests/test_quickstart.py` - Quickstart тестове
- `scripts/test_all_examples_comprehensive.py` - Comprehensive test runner

---

**Дата на имплементация:** ноември 2025  
**Версия:** 1.0  
**Статус:** ✅ Имплементирано

