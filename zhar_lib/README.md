# ЖАР Библиотека

Интегрирана система за примери, грешки, анализ и автоматизация на работа с ЖАР.

## Възможности

### 📚 Примери (ExamplesLibrary)
- Лесен достъп до всички примерни програми
- Търсене и категоризиране
- Изпълнение на примери
- Информация за примери

### 🔍 Грешки (ErrorAnalyzer)
- Анализ и категоризиране на грешки
- История на грешките
- Предложения за решаване
- Статистика за грешки

### 📊 Анализ (CodeAnalyzer)
- Метрики за код (сложност, функции, statements)
- Анализ на производителност
- Сравнение на кодове
- Benchmark инструменти

### ⚡ Автоматизация (AutomationTools)
- Batch изпълнение на примери
- Автоматичен анализ на всички примери
- Намиране на проблемни примери
- Генериране на отчети
- Бърз тест на код

## Използване

### Основно използване

```python
from zhar_lib import ExamplesLibrary, ErrorAnalyzer, CodeAnalyzer, AutomationTools

# Примери
examples = ExamplesLibrary()
all_examples = examples.list_examples()
result = examples.run_example("basic/hello.zhar")

# Грешки
error_analyzer = ErrorAnalyzer()
report = error_analyzer.analyze_error(exception)
stats = error_analyzer.get_error_statistics()

# Анализ
analyzer = CodeAnalyzer()
analysis = analyzer.analyze_code(code)
metrics = analysis["metrics"]
performance = analysis["performance"]

# Автоматизация
automation = AutomationTools()
batch_results = automation.run_example_batch(["example1.zhar", "example2.zhar"])
report = automation.generate_report("report.json")
```

### CLI интерфейс

```bash
# Списък с примери
python -m zhar_lib examples list

# Анализ на файл
python -m zhar_lib analyze file.zhar

# Batch тест
python -m zhar_lib test examples/

# Генериране на отчет
python -m zhar_lib report
```

## Структура

```
zhar_lib/
├── __init__.py          # Главен модул
├── examples.py          # Библиотека с примери
├── errors.py            # Анализатор на грешки
├── analysis.py          # Инструменти за анализ
├── automation.py        # Инструменти за автоматизация
└── README.md            # Документация
```

## Примери

### Анализ на код

```python
from zhar_lib import CodeAnalyzer

analyzer = CodeAnalyzer()
result = analyzer.analyze_code("""
нека х = 5
нека у = 10
нека сума = х + у
печат(сума)
""")

print(f"Statements: {result['metrics']['statements']}")
print(f"Execution time: {result['performance']['execution_time']:.4f}s")
```

### Batch тест на примери

```python
from zhar_lib import AutomationTools

automation = AutomationTools()
results = automation.run_example_batch([
    "basic/hello.zhar",
    "basic/variables.zhar",
    "basic/functions.zhar"
])

print(f"Успешни: {results['success']}/{results['total']}")
```

### Анализ на грешки

```python
from zhar_lib import ErrorAnalyzer

analyzer = ErrorAnalyzer()
try:
    # код който може да хвърли грешка
    pass
except Exception as e:
    report = analyzer.analyze_error(e)
    print(f"Категория: {analyzer._categorize_error(str(e))}")
    print(f"Предложения: {report.suggestions}")
```

## Лиценз

Вижте главния LICENSE файл на проекта.

