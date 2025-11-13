# Golden файлове

Канонични примери за регресионно тестване. Тези файлове се използват за валидация на лексера, парсера и компилатора.

## 📊 Статистика

- **Общо файлове:** 50+
- **Категории:** basic, quickstart, tutorial, 1.9.1, golden
- **Performance:** Всички файлове се изпълняват под 1 секунда

## 📁 Файлове

### Основни golden файлове
- `hello_world.zhar` - Базов "Здравей, свят!" пример
- `arithmetic.zhar` - Аритметични операции
- `expressions.zhar` - Изрази
- `functions.zhar` - Функции
- `if_else.zhar` - Условни конструкции
- `literals.zhar` - Литерали
- `loops.zhar` - Цикли

### Basic примери (23 файла)
- `basic_hello.zhar`, `basic_demo.zhar`
- `basic_ex01_hello.zhar` до `basic_ex15_power.zhar`
- `basic_fib.zhar`, `basic_t1.zhar`, `basic_t2.zhar`

### Quickstart примери (5 файла)
- `quickstart_basic_examples.zhar`
- `quickstart_function_example.zhar`
- `quickstart_conditional_example.zhar`
- `quickstart_import_example.zhar`
- `quickstart_loop_example.zhar`

### Tutorial примери (6 файла)
- `tutorial_математика.zhar`
- `tutorial_променливи.zhar`
- `tutorial_условие.zhar`
- `tutorial_функции.zhar`
- И други...

### 1.9.1 примери (5 файла)
- `1.9.1_basic_attributes.zhar`
- `1.9.1_nested_objects.zhar`
- `1.9.1_object_methods.zhar`
- `1.9.1_person_example.zhar`
- `1.9.1_point_geometry.zhar`

## 🚀 Използване

### Тестове
- **Golden file тестове:** `tests/golden/test_golden_files.py`
- **Performance тестове:** `tests/golden/test_golden_performance.py`
- **EBNF coverage:** `tests/golden/ebnf_coverage.py`

### Изпълнение
```bash
# Всички golden тестове
pytest tests/golden/ -v -m golden

# Performance тестове
pytest tests/golden/test_golden_performance.py -v -m performance
```

## 🔧 Актуализация

### Автоматично разширяване
```bash
python3 scripts/expand_golden_files.py
```

Скриптът автоматично:
- Намира най-добрите примери от `examples/`
- Копира ги в `examples/golden/`
- Следва приоритети (basic > quickstart > tutorial)

### Ръчно добавяне
1. Създай `.zhar` файл в `examples/golden/`
2. Увери се че файлът:
   - Парсира без грешки
   - Изпълнява се под 1 секунда
   - Има поне един statement

## 📚 Документация

- [Golden Tests README](../../tests/golden/README.md) - Пълна документация
- [Golden Tests Complete](../../GOLDEN_TESTS_COMPLETE.md) - Обобщение

---

**Последна актуализация:** 2025-01-27

