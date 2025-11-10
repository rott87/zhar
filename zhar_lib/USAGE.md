# ЖАР Библиотека - Ръководство за използване

## Бърз старт

### Python API

```python
from zhar_lib import ExamplesLibrary, ErrorAnalyzer, CodeAnalyzer, AutomationTools

# Примери
examples = ExamplesLibrary()
all_examples = examples.list_examples()
result = examples.run_example("basic/hello.zhar")

# Анализ на грешки
error_analyzer = ErrorAnalyzer()
try:
    # код
    pass
except Exception as e:
    report = error_analyzer.analyze_error(e)
    print(f"Категория: {error_analyzer._categorize_error(str(e))}")
    print(f"Предложения: {report.suggestions}")

# Анализ на код
analyzer = CodeAnalyzer()
analysis = analyzer.analyze_code("""
нека х = 5
печат(х)
""")
print(f"Statements: {analysis['metrics']['statements']}")
print(f"Execution time: {analysis['performance']['execution_time']:.4f}s")

# Автоматизация
automation = AutomationTools()
batch_results = automation.run_example_batch([
    "basic/ex01_hello.zhar",
    "basic/ex02_arith_basic.zhar"
])
print(f"Успешни: {batch_results['success']}/{batch_results['total']}")
```

### CLI интерфейс

```bash
# Списък с примери
python -m zhar_lib.cli examples list
python -m zhar_lib.cli examples list --category basic

# Информация за пример
python -m zhar_lib.cli examples info --path basic/ex01_hello.zhar

# Изпълнение на пример
python -m zhar_lib.cli examples run --path basic/ex01_hello.zhar

# Търсене на примери
python -m zhar_lib.cli examples search --query "hello"

# Анализ на файл
python -m zhar_lib.cli analyze --file examples/basic/ex01_hello.zhar

# Batch тест
python -m zhar_lib.cli test --examples basic/

# Генериране на отчет
python -m zhar_lib.cli report --output report.json
```

## Примери за използване

### 1. Анализ на код

```python
from zhar_lib import CodeAnalyzer

analyzer = CodeAnalyzer()
result = analyzer.analyze_code("""
нека х = 5
нека у = 10
нека сума = х + у
печат(сума)
""")

if result["success"]:
    metrics = result["metrics"]
    perf = result["performance"]
    print(f"Statements: {metrics['statements']}")
    print(f"Functions: {metrics['functions']}")
    print(f"Complexity: {metrics['complexity']}")
    print(f"Execution time: {perf['execution_time']:.4f}s")
```

### 2. Batch тест на примери

```python
from zhar_lib import AutomationTools

automation = AutomationTools()
results = automation.run_example_batch([
    "basic/ex01_hello.zhar",
    "basic/ex02_arith_basic.zhar",
    "basic/ex03_arith_precedence.zhar"
], stop_on_error=False)

print(f"Резултати: {results['success']}/{results['total']} успешни")
for r in results["results"]:
    if not r["success"]:
        print(f"❌ {r['path']}: {r.get('error')}")
```

### 3. Анализ на грешки

```python
from zhar_lib import ErrorAnalyzer

analyzer = ErrorAnalyzer()
try:
    # код който може да хвърли грешка
    pass
except Exception as e:
    report = analyzer.analyze_error(e)
    print(f"Тип: {report.error_type}")
    print(f"Категория: {analyzer._categorize_error(str(e))}")
    print(f"Предложения:")
    for suggestion in report.suggestions:
        print(f"  - {suggestion}")
```

### 4. Генериране на отчет

```python
from zhar_lib import AutomationTools

automation = AutomationTools()
report_json = automation.generate_report("report.json")
print("✅ Отчетът е запазен в report.json")
```

### 5. Намиране на проблемни примери

```python
from zhar_lib import AutomationTools

automation = AutomationTools()
problematic = automation.find_problematic_examples(threshold=1.0)

print(f"Намерени {len(problematic)} проблемни примери:")
for p in problematic:
    print(f"  - {p['path']}: {p['issue']}")
```

## API Документация

### ExamplesLibrary

- `list_examples(category=None)` - Списък с примери
- `get_example(path)` - Съдържание на пример
- `get_categories()` - Списък с категории
- `search_examples(query)` - Търсене на примери
- `run_example(path)` - Изпълнение на пример

### ErrorAnalyzer

- `analyze_error(error)` - Анализ на грешка
- `get_error_statistics()` - Статистика за грешки
- `find_similar_errors(error_msg, limit=5)` - Намиране на подобни грешки
- `clear_history()` - Изчистване на историята

### CodeAnalyzer

- `analyze_code(code, file_path=None)` - Анализ на код
- `analyze_file(file_path)` - Анализ на файл
- `compare_codes(code1, code2)` - Сравнение на кодове
- `benchmark_code(code, iterations=100)` - Benchmark на код

### AutomationTools

- `run_example_batch(examples, stop_on_error=False)` - Batch изпълнение
- `analyze_all_examples()` - Анализ на всички примери
- `find_problematic_examples(threshold=1.0)` - Намиране на проблемни примери
- `generate_report(output_path=None)` - Генериране на отчет
- `quick_test(code)` - Бърз тест на код
- `auto_fix_suggestions(code)` - Предложения за корекции

