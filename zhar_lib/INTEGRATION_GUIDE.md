# Ръководство за интеграция на библиотеката

## Автоматично докладване на грешки

Библиотеката автоматично докладва всички грешки, които възникват в core модулите.

### Интегрирани модули

1. **VM (Virtual Machine)** - `core/vm.py`
   - Автоматично докладва всички грешки при изпълнение
   - Добавя контекст: `{"component": "VM", "operation": "run"}`

2. **Parser** - `core/parser.py`
   - Автоматично докладва синтактични грешки
   - Добавя контекст: `{"component": "Parser", "operation": "_sym" или "_take"}`

3. **AutomationTools** - `zhar_lib/automation.py`
   - Автоматично докладва грешки при batch изпълнение
   - Търси подобни примери при грешки

### Как работи

```python
from zhar_lib import report_error, get_error_reporter

# Ръчно докладване
try:
    # код
    pass
except Exception as e:
    report_error(e, {"component": "MyModule", "operation": "my_function"})

# Автоматично докладване (вече интегрирано)
# Всички грешки в VM и Parser се докладват автоматично
```

### Достъп до докладите

```python
from zhar_lib import get_error_reporter

reporter = get_error_reporter()

# Последни грешки
recent = reporter.get_recent_errors(limit=10)

# Обобщение
summary = reporter.get_error_summary()
print(summary["statistics"])
print(summary["recent_errors"])
```

### Файлове с доклади

Докладите се запазват в: `data/error_reports/`

Формат: `error_YYYYMMDD_HHMMSS_ErrorType.json`

## Автоматично извличане на примери

Библиотеката автоматично извлича примери при грешки и тестване.

### Използване

```python
from zhar_lib import ExampleExtractor, AutomationTools

extractor = ExampleExtractor()

# Извличане по ключова дума
examples = extractor.extract_by_keyword("hello")

# Извличане по категория
examples = extractor.extract_by_category("basic")

# Намиране на подобни примери
similar = extractor.extract_similar_examples("нека х = 5\nпечат(х)", limit=5)

# Извличане на работещи примери
working = extractor.extract_working_examples()
```

### Автоматично в AutomationTools

```python
from zhar_lib import AutomationTools

automation = AutomationTools()

# При quick_test автоматично търси подобни примери
result = automation.quick_test("нека х = 5\nпечат(х)")

if result.success:
    print("Подобни примери:", result.data.get("similar_examples", []))
else:
    print("Грешка:", result.error)
    print("Подобни примери за решаване:", result.data.get("similar_examples", []))
```

## Интеграция с core модули

### Декоратор за автоматично докладване

```python
from zhar_lib import auto_report_errors

@auto_report_errors
def my_function():
    # Всички грешки се докладват автоматично
    pass
```

### Ръчна интеграция

```python
from zhar_lib import report_error

def my_function():
    try:
        # код
        pass
    except Exception as e:
        report_error(e, {"component": "MyModule", "operation": "my_function"})
        raise
```

## Пример за пълна интеграция

```python
from zhar_lib import (
    get_error_reporter,
    get_integration,
    ExampleExtractor,
    AutomationTools,
)

# Инициализиране
reporter = get_error_reporter()
integration = get_integration()
extractor = ExampleExtractor()
automation = AutomationTools()

# Тест с автоматично докладване и извличане на примери
result = automation.quick_test("""
нека х = 5
нека у = 10
нека сума = х + у
печат(сума)
""")

if result.success:
    print("✅ Успешно!")
    print("Подобни примери:", result.data.get("similar_examples", []))
else:
    print("❌ Грешка:", result.error)
    print("Предложения:", result.data.get("error_analysis", {}).get("suggestions", []))
    print("Подобни примери:", result.data.get("similar_examples", []))

# Проверка на докладите
summary = reporter.get_error_summary()
print(f"Общо грешки: {summary['statistics']['total']}")
```

## Конфигурация

### Изключване на автоматично докладване

```python
from zhar_lib import ErrorReporter

# Създаване на reporter без автоматично докладване
reporter = ErrorReporter(auto_report=False)
```

### Промяна на директорията за доклади

```python
from zhar_lib import ErrorReporter

reporter = ErrorReporter()
reporter.reports_dir = Path("/custom/path/error_reports")
```

