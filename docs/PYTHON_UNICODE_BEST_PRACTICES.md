# Python Unicode Best Practices за ЖАР

Този документ описва най-добрите практики за работа с Unicode в Python код на ЖАР.

## 1. CLI приложения - Реконфигуриране на I/O потоци

### Проблем
Python 3 е UTF-8 по подразбиране, но на някои системи (особено Windows или CI среди) локалата може да не е настроена правилно, което води до проблеми с извеждането на Unicode текст.

### Решение
Реконфигурирай `stdout`, `stderr` и `stdin` за UTF-8 в началото на CLI приложението.

### Имплементация

#### Вариант 1: Директно реконфигуриране
```python
import sys

# Реконфигуриране на stdout/stderr/stdin за UTF-8 (Python 3.7+)
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")
if hasattr(sys.stdin, "reconfigure"):
    sys.stdin.reconfigure(encoding="utf-8")
```

#### Вариант 2: Използване на утилитата
```python
from core.utf8_init import ensure_utf8_io

# В началото на CLI приложението
ensure_utf8_io()
```

### Кога да използваш
- **Всички CLI приложения** - гарантира правилно извеждане на Unicode
- **Скриптове за тестване** - осигурява правилно логване
- **CI/CD скриптове** - гарантира правилна работа в различни среди

## 2. Нормализация на Unicode

### Проблем
Unicode текст може да бъде представен в различни форми (NFC, NFD, NFKC, NFKD), което води до проблеми при сравнение и търсене.

### Решение
Използвай `unicodedata.normalize('NFC', s)` за нормализация до NFC форма.

### Имплементация

#### Директно използване
```python
from unicodedata import normalize

# Нормализирай текст до NFC форма
text = normalize('NFC', text)
```

#### Използване на утилитата
```python
from core.unicode_utils import normalize_to_nfc

# Нормализирай текст до NFC форма
text = normalize_to_nfc(text)
```

### Кога да използваш
- **Преди сравнение на низове** - гарантира правилно сравнение
- **Преди търсене в ключови думи** - осигурява правилно разпознаване
- **Преди запис във файл** - гарантира консистентност

## 3. Регулярни изрази (Regex)

### Проблем
Някои regex библиотеки не са Unicode-осведомени по подразбиране.

### Решение
Използвай вградената `re` библиотека с `re.UNICODE` флаг (което е по подразбиране в Python 3), или използвай `regex` пакета за по-силни Unicode класове.

### Имплементация

#### Вградената `re` библиотека
```python
import re

# re.UNICODE е по подразбиране в Python 3
pattern = re.compile(r'\w+', re.UNICODE)
matches = pattern.findall("български текст")
```

#### `regex` пакета (за по-силни Unicode класове)
```python
import regex

# regex поддържа Unicode property escapes
pattern = regex.compile(r'\p{L}+')  # Всички Unicode букви
matches = pattern.findall("български текст")
```

### Кога да използваш
- **Вградената `re`** - за повечето случаи (по подразбиране)
- **`regex` пакета** - за по-сложни Unicode операции (property escapes, графеми)

## 4. Файлов I/O

### Проблем
Отварянето на файлове без указание на encoding може да причини проблеми с Unicode.

### Решение
Винаги указвай `encoding='utf-8'` при отваряне на файлове.

### Имплементация

#### Четене от файл
```python
# Винаги указвай encoding='utf-8'
with open('file.txt', 'r', encoding='utf-8') as f:
    content = f.read()
```

#### Запис във файл
```python
# Винаги указвай encoding='utf-8'
with open('file.txt', 'w', encoding='utf-8') as f:
    f.write(content)
```

#### Използване на `pathlib`
```python
from pathlib import Path

# pathlib.Path.read_text/write_text използват UTF-8 по подразбиране
content = Path('file.txt').read_text(encoding='utf-8')
Path('file.txt').write_text(content, encoding='utf-8')
```

### Кога да използваш
- **Всички файлови операции** - гарантира правилна обработка на Unicode
- **Конфигурационни файлове** - осигурява правилно четене/запис
- **Логове** - гарантира правилно логване на Unicode текст

## 5. Локализация и форматиране

### Проблем
Форматирането на числа, дати и други данни може да зависи от локалата.

### Решение
Използвай `babel` или `locale/gettext` за локализация и форматиране.

### Имплементация

#### Използване на `locale`
```python
import locale

# Настрой локала (по желание)
try:
    locale.setlocale(locale.LC_ALL, 'bg_BG.UTF-8')
except locale.Error:
    # Fallback ако локалата не е налична
    pass

# Форматиране на числа
formatted = locale.format_string("%d", 1234, grouping=True)
```

#### Използване на `babel`
```python
from babel import numbers, dates

# Форматиране на числа
formatted = numbers.format_number(1234, locale='bg_BG')

# Форматиране на дати
formatted = dates.format_date(date, locale='bg_BG')
```

### Кога да използваш
- **Форматиране на числа** - за локално-специфично форматиране
- **Форматиране на дати** - за локално-специфично форматиране
- **Интернационализация (i18n)** - за поддръжка на множество езици

## 6. Проверка на encoding

### Проблем
Някои операции могат да работят с bytes вместо strings.

### Решение
Използвай утилитите от `core.unicode_utils` за конвертиране между bytes и strings.

### Имплементация

#### Конвертиране на bytes към string
```python
from core.unicode_utils import ensure_utf8

# Конвертирай bytes до UTF-8 string
text = ensure_utf8(bytes_data)
```

#### Конвертиране на string към bytes
```python
from core.unicode_utils import ensure_utf8_bytes

# Конвертирай string до UTF-8 bytes
bytes_data = ensure_utf8_bytes(text)
```

### Кога да използваш
- **Работа с binary данни** - за конвертиране между bytes и strings
- **Работа с мрежови протоколи** - за правилна обработка на данни
- **Работа с файлови системи** - за правилна обработка на пътища

## 7. Чеклист за разработчици

### При създаване на нов CLI модул
- [ ] Импортирай `ensure_utf8_io()` от `core.utf8_init` в началото
- [ ] Извикай `ensure_utf8_io()` преди всякаква I/O операция
- [ ] Винаги указвай `encoding='utf-8'` при отваряне на файлове

### При работа с Unicode текст
- [ ] Нормализирай текст до NFC форма преди сравнение/търсене
- [ ] Използвай `re.UNICODE` флаг при regex операции (по подразбиране в Python 3)
- [ ] Използвай `unicodedata.normalize('NFC', s)` за нормализация

### При работа с файлове
- [ ] Винаги указвай `encoding='utf-8'` при отваряне на файлове
- [ ] Използвай `pathlib.Path.read_text/write_text` с `encoding='utf-8'`
- [ ] Проверявай за `UnicodeDecodeError` при четене на файлове

### При локализация
- [ ] Използвай `babel` за форматиране на числа и дати
- [ ] Обработвай `locale.Error` при настройване на локала
- [ ] Предостави fallback за системи без поддръжка на локала

## 8. Референции

- [Python Unicode HOWTO](https://docs.python.org/3/howto/unicode.html)
- [Unicode Normalization Forms](https://unicode.org/reports/tr15/)
- [Babel Documentation](https://babel.pocoo.org/)
- [Python locale Module](https://docs.python.org/3/library/locale.html)

---

**Дата на създаване:** ноември 2025  
**Версия:** 1.0  
**Статус:** ✅ Актуализирано

