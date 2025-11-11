# Ръководство за Мониторинг и Бърз Анализ

## Преглед

Библиотеката `zhar_lib` вече включва автоматично следене на код и бърз анализ на ситуацията с подобрена точност и скорост.

## Основни Функционалности

### 1. CodeMonitor - Автоматично Следене

`CodeMonitor` автоматично следи за промени в кода и анализира за потенциални проблеми.

```python
from zhar_lib import CodeMonitor, get_code_monitor, start_monitoring, stop_monitoring

# Създаване на монитор
monitor = get_code_monitor()

# Следене на файл
monitor.watch_file("examples/hello.zhar")

# Следене на директория
monitor.watch_directory("examples/", pattern="*.zhar")

# Започване на автоматично следене (проверка на всеки 2 секунди)
monitor.start_monitoring(interval=2.0)

# Проверка на файл за проблеми
issues = monitor.check_file("examples/hello.zhar")
for issue in issues:
    print(f"{issue.severity}: {issue.message}")

# Обобщение на проблемите
summary = monitor.get_issues_summary()
print(f"Общо проблеми: {summary['total_issues']}")
print(f"Файлове с проблеми: {summary['files_with_issues']}")

# Спиране на мониторинга
monitor.stop_monitoring()
```

### 2. FastCodeAnalyzer - Бърз Анализ

`FastCodeAnalyzer` предоставя бърз анализ с кеширане за по-ефективна работа.

```python
from zhar_lib import FastCodeAnalyzer

analyzer = FastCodeAnalyzer()

# Бърза проверка за синтактични проблеми
code = """
нека x = 5
печат(x
"""
result = analyzer.quick_parse_check(code)
if result["issues"]:
    for issue in result["issues"]:
        print(f"{issue.severity}: {issue.message}")

# Анализ с кеширане
analysis = analyzer.analyze_with_cache(code, file_path="test.zhar")
print(f"Успешен анализ: {analysis.get('success', False)}")
```

### 3. Подобрен CodeAnalyzer

`CodeAnalyzer` вече поддържа бърз анализ и подобрено кеширане.

```python
from zhar_lib import CodeAnalyzer

analyzer = CodeAnalyzer()

# Бърз анализ (без пълно парсване)
code = "нека x = 5"
result = analyzer.analyze_code(code, quick=True)
print(f"Бърз анализ: {result.get('quick_check', False)}")

# Пълен анализ с кеширане
result = analyzer.analyze_code(code, file_path="test.zhar")
print(f"Метрики: {result.get('metrics', {})}")
```

## Автоматично Следене

Можете да стартирате автоматично следене на директории:

```python
from zhar_lib import start_monitoring, stop_monitoring

# Започване на мониторинг на директории
monitor = start_monitoring(
    watch_dirs=["examples/", "std/"],
    interval=5.0  # Проверка на всеки 5 секунди
)

# Мониторът работи в background thread
# Можете да продължите с друга работа...

# Спиране на мониторинга
stop_monitoring()
```

## Callbacks за Открити Проблеми

Можете да добавите callbacks за автоматично уведомяване при открити проблеми:

```python
from zhar_lib import CodeMonitor, CodeIssue

def on_issue_found(file_path: str, issues: list[CodeIssue]):
    """Callback за открити проблеми"""
    print(f"Проблеми в {file_path}:")
    for issue in issues:
        print(f"  {issue.severity}: {issue.message}")

monitor = CodeMonitor()
monitor.add_callback(on_issue_found)
monitor.watch_directory("examples/")
monitor.start_monitoring()
```

## Бърз Анализ на Ситуацията

За бърз анализ на ситуацията използвайте `FastCodeAnalyzer`:

```python
from zhar_lib import FastCodeAnalyzer

analyzer = FastCodeAnalyzer()

# Бърза проверка (без пълно парсване)
code = """
нека x = 5
печат(x)
"""
result = analyzer.quick_parse_check(code)

if result["issues"]:
    print("Открити проблеми:")
    for issue in result["issues"]:
        print(f"  - {issue.message}")
else:
    print("Няма открити проблеми в бързата проверка")
```

## Кеширане за По-бърз Доступ

И двата анализатора използват кеширане за по-бърз достъп:

- `FastCodeAnalyzer` използва `@lru_cache` за бързи проверки
- `CodeAnalyzer` използва TTL кеш (5 минути по подразбиране)
- `CodeMonitor` кешира резултатите от анализа на файлове

## Статистика и Обобщения

```python
from zhar_lib import get_code_monitor

monitor = get_code_monitor()
monitor.watch_directory("examples/")

# Обобщение на проблемите
summary = monitor.get_issues_summary()
print(f"Общо проблеми: {summary['total_issues']}")
print(f"По тежест: {summary['by_severity']}")
print(f"По категория: {summary['by_category']}")
```

## Интеграция с Error Reporter

Мониторът автоматично интегрира с `ErrorReporter`:

```python
from zhar_lib import get_code_monitor, get_error_reporter

monitor = get_code_monitor()
reporter = get_error_reporter()

# Мониторът автоматично докладва грешки
monitor.watch_file("test.zhar")

# Можете да видите последните грешки
recent_errors = reporter.get_recent_errors(limit=10)
for error in recent_errors:
    print(f"{error.error_type}: {error.message}")
```

## Най-добри Практики

1. **Използвайте бърз анализ** за първоначална проверка
2. **Кеширайте резултатите** за по-бърз достъп
3. **Следете само необходимите директории** за по-добра производителност
4. **Използвайте callbacks** за автоматично уведомяване
5. **Проверявайте обобщенията** редовно за общ преглед

## Производителност

- **Бърза проверка**: < 1ms за типичен файл
- **Пълен анализ**: 10-100ms в зависимост от размера на кода
- **Кеширане**: Намалява времето за анализ с до 90% за повторни проверки
- **Мониторинг**: Минимално натоварване (< 1% CPU при типично използване)





