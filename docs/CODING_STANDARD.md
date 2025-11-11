# Базов стандарт за кодиране - ЖАР

## Преглед

Този документ описва базовия стандарт за кодиране, който важи за всички езици в проекта ЖАР (Python, Rust, C++). Стандартът гарантира консистентност, правилна Unicode поддръжка и локализация.

## 1. Кодиране навсякъде: UTF-8, NFC

### Правило
- **Всички файлове се кодират в UTF-8**
- **Всички входни данни и ключови думи се нормализират до NFC (Canonical Composition)**

### Имплементация

#### Python
```python
from core.unicode_utils import normalize_to_nfc

# Нормализирай вход до NFC
text = normalize_to_nfc(user_input)

# Ключови думи се нормализират автоматично в лексера
from core.lexer import lex
tokens = lex(source_code)  # Автоматична NFC нормализация
```

#### Rust
```rust
use unicode_normalization::UnicodeNormalization;

// Нормализирай до NFC
let normalized: String = text.nfc().collect();
```

#### C++
```cpp
#include <unicode/unistr.h>
#include <unicode/normlzr.h>

// Нормализирай до NFC
UnicodeString text("...");
UnicodeString normalized;
Normalizer::normalize(text, UNORM_NFC, normalized);
```

### Валидация
- Всички входни данни се проверяват за валиден UTF-8
- Ключови думи се нормализират преди сравнение
- Файлови пътища се обработват като UTF-8 strings

## 2. Източник на истина за ключовите думи

### Правило
- **Един централизиран файл** (`data/keywords.yaml`) е източникът на истина
- **Генерирани таблици** за Python, Rust и C++ лексери

### Структура
```yaml
keywords:
  - keyword: "ако"
    token: "KW_IF"
    category: "control"
    alternatives: ["когато", "щом"]
```

### Генериране
```bash
# Генерирай таблици за всички лексери
python scripts/generate_keywords.py
```

Това генерира:
- `core/keywords_generated.py` - Python dictionary
- `rust_core/src/keywords_generated.rs` - Rust HashMap
- `core/native/cpp/keywords_generated.cpp` - C++ функции

### Употреба
```python
# Python - автоматично заредени от лексера
from core.lexer import lex
tokens = lex("ако условие тогава печат 'да' край")
```

## 3. Десетичен разделител

### Правило
- **Вътрешно приема само точка (`.`)**
- **Опционална поддръжка на запетая (`,`) чрез флаг**

### Конфигурация
```python
from core.lexer import LexerConfig, lex

# По подразбиране: само точка
config = LexerConfig()
tokens = lex("нека x = 3.14", config)

# Опционално: поддръжка на запетая
config = LexerConfig(allow_comma_decimal=True)
tokens = lex("нека x = 3,14", config)  # Автоматично конвертира до 3.14
```

### Вътрешна обработка
- Запетаята се конвертира автоматично до точка при токениране
- Вътрешно всички числа използват точка
- Конфигурацията е на ниво лексер (не на ниво парсър/VM)

## 4. Файлови пътища

### Правило
- **Пази и обработвай в UTF-8**
- **На Windows – използвай wide API/Path**

### Имплементация

#### Python
```python
from pathlib import Path

# Path обектите автоматично поддържат UTF-8
path = Path("път/до/файл.zhar")
content = path.read_text(encoding="utf-8")
```

#### Rust
```rust
use std::path::PathBuf;

// PathBuf поддържа UTF-8
let path = PathBuf::from("път/до/файл.zhar");
```

#### C++ (Windows)
```cpp
#ifdef _WIN32
#include <windows.h>
#include <string>

// Използвай wide API на Windows
std::wstring wide_path = L"път/до/файл.zhar";
HANDLE file = CreateFileW(wide_path.c_str(), ...);
#else
// На Linux/Mac използвай стандартни UTF-8 пътища
std::string path = "път/до/файл.zhar";
#endif
```

## 5. Конзола/терминал

### Правило
- **Гарантирай UTF-8 изход/вход**
- **Настройвай локализация преди използване**

### Имплементация

#### Python
```python
import sys
import locale

# Настрой UTF-8 encoding
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')
sys.stdin.reconfigure(encoding='utf-8')

# Настрой локализация
locale.setlocale(locale.LC_ALL, 'bg_BG.UTF-8')
```

#### Rust
```rust
use std::io::{self, Write};

// Настрой UTF-8
let stdout = io::stdout();
let mut handle = stdout.lock();
writeln!(handle, "{}", "Български текст")?;
```

#### C++
```cpp
#include <locale>
#include <iostream>

// Настрой локализация
std::locale::global(std::locale("bg_BG.UTF-8"));
std::wcout.imbue(std::locale("bg_BG.UTF-8"));
```

## 6. Регекс/сегментация

### Правило
- **Използвай Unicode-осведомени библиотеки**
- **Правилна обработка на Unicode символи**

### Имплементация

#### Python
```python
import re

# Използвай re.UNICODE флаг (по подразбиране в Python 3)
pattern = re.compile(r'\w+', re.UNICODE)
matches = pattern.findall("български текст")
```

#### Rust
```rust
use regex::Regex;

// Използвай regex crate с unicode feature
let re = Regex::new(r"\w+")?;
let matches: Vec<&str> = re.find_iter("български текст").map(|m| m.as_str()).collect();
```

#### C++
```cpp
#include <regex>

// Използвай std::regex (поддържа Unicode в C++11+)
std::wregex pattern(L"\\w+");
std::wstring text = L"български текст";
std::wsregex_iterator iter(text.begin(), text.end(), pattern);
```

### Unicode категории
- **Идентификатори**: `Lu, Ll, Lt, Lm, Lo, Nl, _` (започва)
- **Продължение**: `Lu, Ll, Lt, Lm, Lo, Nl, Nd, Mn, Mc, Pc, _` (продължава)

## 7. CI: Българска локализация

### Правило
- **LANG=bg_BG.UTF-8**
- **Валидирай, че build/test минават под български locale**

### GitHub Actions
```yaml
- name: Set up Bulgarian locale
  run: |
    sudo apt-get update
    sudo apt-get install -y locales
    sudo locale-gen bg_BG.UTF-8

- name: Run tests
  env:
    LANG: bg_BG.UTF-8
    LC_ALL: bg_BG.UTF-8
    PYTHONIOENCODING: utf-8
  run: pytest tests/
```

### GitLab CI
```yaml
variables:
  LANG: bg_BG.UTF-8
  LC_ALL: bg_BG.UTF-8

before_script:
  - apt-get update -qq && apt-get install -y -qq locales
  - locale-gen bg_BG.UTF-8
  - export LANG=bg_BG.UTF-8
  - export LC_ALL=bg_BG.UTF-8
```

### Локална разработка
```bash
# Настрой локализация
export LANG=bg_BG.UTF-8
export LC_ALL=bg_BG.UTF-8
export PYTHONIOENCODING=utf-8

# Провери налични локализации
locale -a | grep bg_BG

# Генерирай локализация (ако липсва)
sudo locale-gen bg_BG.UTF-8
```

## 8. Тестване

### Валидация на стандарта
```python
# Тест за NFC нормализация
def test_nfc_normalization():
    from core.unicode_utils import normalize_to_nfc
    # Тест с различни Unicode форми
    assert normalize_to_nfc("ако") == "ако"

# Тест за ключови думи
def test_keywords():
    from core.lexer import lex
    tokens = lex("ако условие тогава печат 'да' край")
    assert tokens[0].kind == "KW_IF"

# Тест за десетичен разделител
def test_decimal_separator():
    from core.lexer import LexerConfig, lex
    config = LexerConfig(allow_comma_decimal=True)
    tokens = lex("нека x = 3,14")
    assert tokens[4].value == "3.14"  # Конвертирано до точка
```

## 9. Документация

### Референции
- [Unicode Normalization Forms](https://unicode.org/reports/tr15/)
- [UTF-8 Encoding](https://en.wikipedia.org/wiki/UTF-8)
- [Python Unicode HOWTO](https://docs.python.org/3/howto/unicode.html)
- [Rust Unicode Guide](https://doc.rust-lang.org/book/ch08-02-strings.html)

### Вътрешни документи
- `data/keywords.yaml` - Централизирана таблица с ключови думи
- `core/unicode_utils.py` - Unicode утилити
- `scripts/generate_keywords.py` - Генератор на ключови думи

## 10. Чеклист за разработчици

### Преди commit
- [ ] Всички файлове са в UTF-8
- [ ] Ключовите думи са нормализирани до NFC
- [ ] Тестовете минават под `LANG=bg_BG.UTF-8`
- [ ] Файловите пътища се обработват правилно (Windows/Linux)
- [ ] Regex patterns са Unicode-осведомени

### При добавяне на нова ключова дума
- [ ] Добави в `data/keywords.yaml`
- [ ] Регенерирай таблиците: `python scripts/generate_keywords.py`
- [ ] Тествай в Python, Rust и C++ лексери
- [ ] Обнови документацията

### При проблеми с локализация
- [ ] Провери `locale -a | grep bg_BG`
- [ ] Настрой `LANG=bg_BG.UTF-8`
- [ ] Инсталирай локализация: `sudo locale-gen bg_BG.UTF-8`
- [ ] Рестартирай терминала

## Заключение

Този стандарт гарантира консистентност и правилна поддръжка на Unicode и български език в целия проект. Следването на тези правила осигурява, че кодът работи правилно независимо от локализацията на системата.

